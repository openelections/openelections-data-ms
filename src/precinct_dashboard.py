"""Local review dashboard for precinct-name standardization.

    uv run python src/precinct_dashboard.py [--port 8765]

Decisions are written to precincts/crosswalk.csv and precincts/distinct_pairs.csv.
Source CSVs are never modified here (see apply_precinct_crosswalk.py).
"""
import argparse
import csv
import json
import os
import sys
import tempfile
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import combinations
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import precinct_inventory as P  # noqa: E402

CROSSWALK = os.path.join(P.OUT_DIR, "crosswalk.csv")
DISTINCT = os.path.join(P.OUT_DIR, "distinct_pairs.csv")
JOURNAL = os.path.join(P.OUT_DIR, ".journal.jsonl")  # undo log (git-ignored)
CW_COLS = ["county", "raw_precinct", "canonical_precinct", "status", "decided_at", "note"]
DP_COLS = ["county", "name_a", "name_b", "decided_at", "note"]

STATS = {}  # county -> precinct -> election -> stats (loaded once)


def read_table(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_table(path, cols, rows):
    os.makedirs(P.OUT_DIR, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=P.OUT_DIR, suffix=".tmp")
    with os.fdopen(fd, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)  # atomic


def resolver(county):
    m = {r["raw_precinct"]: r["canonical_precinct"] for r in read_table(CROSSWALK)
         if r["county"] == county and r["status"] == "merged"}
    return lambda n: m.get(n, n)


def groups_for_tier(county, tier_letter, cands, stats):
    """Connected components over pairs of a tier; flags groups whose members co-occur."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for c in cands:
        if c["tier"] == tier_letter:
            parent[find(c["a"])] = find(c["b"])
    comps = {}
    for n in list(parent):
        comps.setdefault(find(n), []).append(n)
    out = []
    for names in comps.values():
        names.sort()
        conflict = any(P.cooccur(stats[a], stats[b]) for a, b in combinations(names, 2))
        canon = names[0]
        for n in names[1:]:
            canon = P.default_canonical(stats, canon, n)
        out.append({"names": names, "canonical": canon, "conflict": conflict})
    out.sort(key=lambda g: g["names"][0])
    return out


def county_summary():
    cw = read_table(CROSSWALK)
    dp = read_table(DISTINCT)
    rows = []
    for c in sorted(STATS):
        cands = pending_candidates(c, cw, dp)
        n = {"A": 0, "B": 0, "C": 0}
        for x in cands:
            n[x["tier"]] += 1
        decided = sum(1 for r in cw if r["county"] == c and r["status"] == "merged")
        rows.append({"county": c, "names": len(STATS[c]), "pending": n, "merged": decided})
    return rows


def pending_candidates(county, cw=None, dp=None):
    cw = cw if cw is not None else read_table(CROSSWALK)
    dp = dp if dp is not None else read_table(DISTINCT)
    m = {r["raw_precinct"]: r["canonical_precinct"] for r in cw if r["county"] == county and r["status"] == "merged"}
    res = lambda n: m.get(n, n)  # noqa: E731
    distinct = {frozenset((r["name_a"], r["name_b"])) for r in dp if r["county"] == county}
    out = []
    for c in P.candidates(STATS[county]):
        if res(c["a"]) == res(c["b"]):
            continue
        if frozenset((c["a"], c["b"])) in distinct or frozenset((res(c["a"]), res(c["b"]))) in distinct:
            continue
        out.append(c)
    return out


def county_detail(county):
    stats = STATS[county]
    elections = sorted({e for p in stats.values() for e in p})
    res = resolver(county)
    matrix = [{"name": n, "canonical": res(n), "cells": {e: stats[n][e]["votes"] for e in stats[n]}}
              for n in sorted(stats, key=lambda n: (res(n).lower(), n.lower()))]
    cands = pending_candidates(county)
    for c in cands:
        c["default"] = P.default_canonical(stats, c["a"], c["b"])
        ea, eb = set(stats[c["a"]]), set(stats[c["b"]])
        c["elections_a"], c["elections_b"] = len(ea), len(eb)
        c["overlap"] = len(ea & eb)
        # vote ratio in elections where both names exist (should be empty for true respellings)
        c["ratios"] = [round(stats[c["a"]][e]["votes"] / max(1, stats[c["b"]][e]["votes"]), 2) for e in sorted(ea & eb)][:4]
    return {"county": county, "elections": elections, "matrix": matrix, "candidates": cands,
            "tierA_groups": [g for g in groups_for_tier(county, "A", cands, stats)]}


def journal(entry):
    os.makedirs(P.OUT_DIR, exist_ok=True)
    with open(JOURNAL, "a") as f:
        f.write(json.dumps(entry) + "\n")


def decide(body):
    county, action = body["county"], body["action"]
    names = body["names"]
    stats = STATS[county]
    unknown = [n for n in names if n not in stats]
    if unknown:
        raise ValueError(f"unknown precinct name(s): {unknown}")
    now = datetime.now().isoformat(timespec="seconds")
    note = body.get("note", "")
    if action == "merge":
        canon = body["canonical"].strip()
        if not canon:
            raise ValueError("canonical name required")
        for a, b in combinations(names, 2):
            if P.digits(a) != P.digits(b) or P.suffixes(a) != P.suffixes(b):
                raise ValueError(f"refusing: {a!r} and {b!r} differ in digits or split suffix")
            if P.cooccur(stats[a], stats[b]):
                raise ValueError(f"refusing: {a!r} and {b!r} report the same candidates in one election "
                                 f"(they look like two distinct precincts)")
        rows = read_table(CROSSWALK)
        before = [r for r in rows if r["county"] == county and r["raw_precinct"] in set(names) | {canon}]
        keep = [r for r in rows if r not in before]
        new = []
        for n in sorted(set(names) | {canon}):
            new.append({"county": county, "raw_precinct": n, "canonical_precinct": canon,
                        "status": "canonical" if n == canon else "merged", "decided_at": now, "note": note})
        write_table(CROSSWALK, CW_COLS, keep + new)
        journal({"kind": "merge", "county": county, "before": before, "after": new})
    elif action == "distinct":
        if len(names) != 2:
            raise ValueError("distinct needs exactly two names")
        rows = read_table(DISTINCT)
        new = {"county": county, "name_a": names[0], "name_b": names[1], "decided_at": now, "note": note}
        write_table(DISTINCT, DP_COLS, rows + [new])
        journal({"kind": "distinct", "new": new})
    else:
        raise ValueError("unknown action")


def undo():
    if not os.path.exists(JOURNAL):
        raise ValueError("nothing to undo")
    lines = open(JOURNAL).read().splitlines()
    if not lines:
        raise ValueError("nothing to undo")
    e = json.loads(lines[-1])
    if e["kind"] == "merge":
        rows = read_table(CROSSWALK)
        rows = [r for r in rows if r not in e["after"]] + e["before"]
        write_table(CROSSWALK, CW_COLS, rows)
    else:
        rows = [r for r in read_table(DISTINCT) if r != e["new"]]
        write_table(DISTINCT, DP_COLS, rows)
    open(JOURNAL, "w").write("".join(l + "\n" for l in lines[:-1]))
    return e["kind"]


def drill(county, precinct, election):
    s = STATS[county][precinct][election]
    out = []
    for r in P.read_rows(os.path.join(P.ROOT, s["file"])):
        if (r.get("precinct") or "").strip() == precinct:
            out.append({k: r.get(k, "") for k in ("office", "district", "party", "candidate", "votes")})
    return {"file": s["file"], "rows": out[:300], "total_rows": len(out)}


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/":
                return self._send(200, HTML.encode(), "text/html; charset=utf-8")
            if u.path == "/api/counties":
                return self._send(200, county_summary())
            if u.path == "/api/county":
                return self._send(200, county_detail(q["name"]))
            if u.path == "/api/rows":
                return self._send(200, drill(q["county"], q["precinct"], q["election"]))
            self._send(404, {"error": "not found"})
        except Exception as e:  # noqa: BLE001
            self._send(400, {"error": str(e)})

    def do_POST(self):
        # Reject cross-site form posts: only accept JSON from our own page.
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self._send(415, {"error": "json only"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/decide":
                decide(body)
                return self._send(200, {"ok": True})
            if self.path == "/api/undo":
                return self._send(200, {"ok": True, "undone": undo()})
            self._send(404, {"error": "not found"})
        except Exception as e:  # noqa: BLE001
            self._send(400, {"error": str(e)})

    def log_message(self, *a):
        pass


HTML = r"""<!doctype html><meta charset=utf-8><title>Precinct review</title>
<style>
body{font:14px system-ui;margin:0;color:#222}header{padding:10px 16px;background:#1f3a5f;color:#fff;display:flex;gap:16px;align-items:center}
header a{color:#cde}main{padding:16px}table{border-collapse:collapse}td,th{border:1px solid #ddd;padding:3px 7px;font-size:12px}
th{background:#f3f3f3;position:sticky;top:0}.num{text-align:right}.A{background:#e6f4e6}.B{background:#fff6dc}.C{background:#f2f2f2}
.card{border:1px solid #ccc;border-radius:6px;padding:8px 10px;margin:6px 0;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
button{padding:3px 9px;cursor:pointer}.muted{color:#777;font-size:12px}.err{color:#b00}.cell-miss{background:#fafafa}
.merged td:first-child{color:#777}code{background:#eee;padding:1px 4px}#err{position:fixed;bottom:8px;right:8px}
</style>
<header><b>Precinct name review</b><a href="#" onclick="home();return false">All counties</a>
<button onclick="undo()">Undo last decision</button><span id=err class=err></span></header><main id=m></main>
<script>
const $=s=>document.querySelector(s),m=$('#m');let cur=null;
async function api(p,body){const r=await fetch(p,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});
 const j=await r.json();if(!r.ok){$('#err').textContent=j.error;throw j.error}$('#err').textContent='';return j}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function home(){cur=null;const d=await api('/api/counties');
 m.innerHTML='<h3>Counties</h3><table><tr><th>County<th>Names<th>Tier A<th>Tier B<th>Tier C<th>Merged</tr>'+d.map(c=>
 `<tr><td><a href="#" data-c="${esc(c.county)}">${esc(c.county)}</a><td class=num>${c.names}<td class="num A">${c.pending.A}<td class="num B">${c.pending.B}<td class="num C">${c.pending.C}<td class=num>${c.merged}</tr>`).join('')+'</table>';
 m.querySelectorAll('a[data-c]').forEach(a=>a.onclick=e=>{e.preventDefault();open_(a.dataset.c)})}
async function open_(c){cur=c;const d=await api('/api/county?name='+encodeURIComponent(c));
 const A=d.tierA_groups;
 let h=`<h3>${esc(c)}</h3>`;
 if(A.length)h+=`<div class="card A"><b>Tier A: formatting-only groups (${A.length})</b> <button id=bulk>Merge all non-conflicting Tier A groups</button><div class=muted>Each group is merged to the name used in the most elections. Review the list first.</div></div>`+
  A.map((g,i)=>`<div class="card A"><span>${g.names.map(esc).join(' &nbsp;|&nbsp; ')} &rarr; <code>${esc(g.canonical)}</code></span>${g.conflict?'<span class=err>members co-occur &mdash; not mergeable</span>':`<button data-g=${i}>Merge group</button>`}</div>`).join('');
 const rest=d.candidates.filter(c=>c.tier!='A');
 h+=`<h4>Candidate pairs (B: likely typo, C: weak)</h4>`+(rest.map((c,i)=>`<div class="card ${c.tier}"><b>${c.tier}</b>
  <span>${esc(c.a)} <span class=muted>(${c.elections_a} elec)</span> &nbsp;&#8596;&nbsp; ${esc(c.b)} <span class=muted>(${c.elections_b} elec)</span></span>
  <span class=muted>${c.reason} ${c.score}; both present in ${c.overlap} elec${c.ratios.length?'; vote ratios '+c.ratios.join(','):''}</span>
  <span>canonical: <label><input type=radio name=r${i} value=0 ${c.default==c.a?'checked':''}>${esc(c.a)}</label> <label><input type=radio name=r${i} value=1 ${c.default==c.b?'checked':''}>${esc(c.b)}</label></span>
  <button data-m=${i}>Merge</button><button data-d=${i}>Distinct</button></div>`).join('')||'<p class=muted>None pending.</p>');
 h+=`<h4>Group merge</h4><div class=card>Tick rows below, then canonical: <input id=gc size=30> <button id=gm>Merge ticked</button></div>`;
 h+='<h4>Timeline (total votes per election; blank = name absent)</h4><div style="overflow:auto;max-height:70vh"><table><tr><th><th>Name<th>&rarr; canonical'+d.elections.map(e=>`<th style="writing-mode:vertical-rl">${esc(e)}`).join('')+'</tr>'+
  d.matrix.map(r=>`<tr class="${r.canonical!=r.name?'merged':''}"><td><input type=checkbox data-n="${esc(r.name)}"><td>${esc(r.name)}<td>${r.canonical!=r.name?esc(r.canonical):''}`+
  d.elections.map(e=>r.cells[e]!==undefined?`<td class=num><a href="#" data-p="${esc(r.name)}" data-e="${esc(e)}">${r.cells[e]}</a>`:'<td class=cell-miss>').join('')+'</tr>').join('')+'</table></div><pre id=drill></pre>';
 m.innerHTML=h;
 m.querySelectorAll('[data-g]').forEach(b=>b.onclick=()=>merge(c,A[b.dataset.g].names,A[b.dataset.g].canonical));
 const bulk=$('#bulk');if(bulk)bulk.onclick=async()=>{if(!confirm('Merge '+A.filter(g=>!g.conflict).length+' Tier A groups in '+c+'?'))return;
  for(const g of A.filter(g=>!g.conflict))await api('/api/decide',{county:c,action:'merge',names:g.names,canonical:g.canonical});open_(c)};
 m.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{const i=b.dataset.m,p=rest[i];const v=m.querySelector(`input[name=r${i}]:checked`).value;merge(c,[p.a,p.b],v==0?p.a:p.b)});
 m.querySelectorAll('[data-d]').forEach(b=>b.onclick=async()=>{const p=rest[b.dataset.d];await api('/api/decide',{county:c,action:'distinct',names:[p.a,p.b]});open_(c)});
 $('#gm').onclick=()=>{const n=[...m.querySelectorAll('input[data-n]:checked')].map(x=>x.dataset.n);if(n.length<2)return $('#err').textContent='tick 2+ rows';merge(c,n,$('#gc').value||n[0])};
 m.querySelectorAll('a[data-p]').forEach(a=>a.onclick=async e=>{e.preventDefault();const r=await api(`/api/rows?county=${encodeURIComponent(c)}&precinct=${encodeURIComponent(a.dataset.p)}&election=${encodeURIComponent(a.dataset.e)}`);
  $('#drill').textContent=r.file+` (${r.total_rows} rows)\n`+r.rows.map(x=>[x.office,x.district,x.party,x.candidate,x.votes].join(' | ')).join('\n')})}
async function merge(c,names,canon){await api('/api/decide',{county:c,action:'merge',names,canonical:canon});open_(c)}
async function undo(){try{await api('/api/undo',{});cur?open_(cur):home()}catch(e){}}
home();
</script>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    print("Loading precinct data...")
    STATS.update(P.load())
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), H)
    print(f"Dashboard on http://localhost:{args.port}  (Ctrl-C to stop)")
    srv.serve_forever()


if __name__ == "__main__":
    main()
