"""Build the offline settlement explorer from the aligned strawberry traces."""

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSITIONS = [f"{x}_{y}" for x in ("Front", "Middle", "Rear") for y in ("Top", "Middle", "Bottom")]


def complete_windows(source):
    """Partition before filtering, so gaps cannot shift the next window."""
    shipments = {}
    with source.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["shipment"] not in {"S1", "S2", "S3", "S4", "S5", "S6"}:
                raise ValueError("Unexpected shipment identifier")
            minute = float(row["time_min"])
            values = [float(row[p] or "nan") for p in POSITIONS]
            shipments.setdefault(row["shipment"], []).append((minute, values))
    windows = {}
    for name, rows in sorted(shipments.items()):
        kept = []
        for start in range(0, len(rows) - 5, 6):
            block = rows[start : start + 6]
            t = block[0][0]
            if math.isfinite(t) and all(
                minute == t + 10 * k and all(map(math.isfinite, values))
                for k, (minute, values) in enumerate(block)
            ):
                kept.append([t, [values for _, values in block]])
        if kept:
            windows[name] = kept
    if not windows:
        raise ValueError("No complete six-sample windows")
    return windows


PAGE = r'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>The price of transparency · Strawberry shipment explorer</title>
<style>
:root{--ink:#173b37;--jade:#08675e;--clay:#973e29;--paper:#f7f6ef;--line:#d7dfd7;--muted:#49645f}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);margin:0;font:16px/1.48 system-ui,sans-serif}
main{width:min(1100px,95%);margin:24px auto}
header,.row,.group{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{border-bottom:1px solid #9dafaa;padding:0 0 12px}
.kicker,.caps,label{font-weight:700;font-size:.75rem;letter-spacing:.09em;text-transform:uppercase}
.kicker{display:flex;align-items:center;gap:.6rem}
.mark{background:var(--jade);width:17px;height:17px;display:inline-block;border-radius:50% 50% 2px 50%;transform:rotate(45deg)}
p,h1,h2{margin:0}
h1{font:normal clamp(2.15rem,5vw,3.65rem)/1.04 Georgia,serif;letter-spacing:-.04em;margin:20px 0 10px}
h2{font-size:1.12rem;letter-spacing:-.025em}
p{max-width:80ch}
a,.link{color:var(--jade);text-decoration:underline;text-underline-offset:3px}
button,select{font:inherit;color:inherit;background:white;border:1px solid #93a8a2;border-radius:8px;min-height:39px;cursor:pointer;padding:5px 10px}
button:hover,select:hover{border-color:var(--jade);box-shadow:0 0 0 1px var(--jade)}
button:disabled{opacity:.4;cursor:default;box-shadow:none}
:focus-visible{outline:3px solid #915114;outline-offset:3px}
.link{background:none;border:0;min-height:32px;padding:2px;font-size:.875rem}
.link:hover{box-shadow:none;text-decoration-thickness:2px}
label{display:block;margin-bottom:5px}
.filters{margin:18px 0 12px;display:flex;align-items:end;gap:16px;flex-wrap:wrap}
.filters select{min-width:90px}
#win{min-width:175px}
.group{justify-content:start;gap:6px}
.layout{display:grid;grid-template-columns:1fr 1.27fr;gap:14px}
section{padding:19px;background:white;border:1px solid var(--line);border-radius:16px;min-width:0}
.muted,footer,.hint{color:var(--muted);font-size:.875rem}
#grid{display:grid;grid-template-columns:auto repeat(3,minmax(0,1fr));align-items:center;gap:7px;margin:16px 0 12px;text-align:center}
#grid span{font-size:.8rem;font-weight:600}
.cell{padding:8px 0;min-height:66px;font-variant-numeric:tabular-nums}
.cell[aria-pressed=true]{border:2px solid var(--jade);background:#e1f1e9;color:#055f53}
.cell.hot[aria-pressed=true]{border-color:var(--clay);background:#fceadd;color:#812e17}
.cell[aria-pressed=false]{border:1px dashed #809a90;color:#52635e;background:#f6f7f5}
.cell small{display:block;font-size:.72rem}
#profile{width:100%;margin:0 0 5px}
.account{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:15px 0}
.card{border-radius:12px;padding:13px;background:#e2f2eb;color:#06574e}
.card.loss{background:#fceadd;color:#85321e}
.card strong{font-size:clamp(1.6rem,3.5vw,2.25rem);font-weight:650;display:block;letter-spacing:-.04em}
.card small{display:block}
table{width:100%;font-size:.842rem;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{text-align:center;padding:6px 1px;border-bottom:1px solid var(--line)}
th:first-child{text-align:left}
td.on{font-weight:750;color:var(--clay);background:#fceadd}
#verdict{font-weight:650;font-size:1.02rem;margin:12px 0 4px}
#summary{margin:14px 0;padding:13px 17px;color:#fff;background:#124e47;border-radius:12px}
#summary strong{color:#f4d98a}
footer{margin:16px 1px 20px}
footer p{max-width:none;margin-top:6px}
@media(max-width:820px){.layout{grid-template-columns:1fr}.filters{gap:8px}.filters select,#win{min-width:0}}
@media(max-width:500px){section{padding:12px}.account{gap:6px}.card{padding:8px}.card .caps{letter-spacing:0}table{font-size:.74rem}.group{gap:3px}#grid{gap:5px}.cell{font-size:.9rem}main{margin:12px auto}}
</style>
<main>
<header><span class="kicker"><i class="mark" aria-hidden="true"></i>The price of transparency</span>
<span class="muted">Strawberries · Cold-chain settlement simulator</span></header>
<h1>Same shipment, different payout?</h1>
<p>Choose the sensors a contract can see. Compare what two payment rules would credit for the same hour of temperature data.</p>
<noscript>This offline explorer needs JavaScript enabled.</noscript>
<div class="filters">
<div><label for="ship">Shipment</label><select id="ship"></select></div>
<div><label for="win">Window start · elapsed time</label><div class="group">
<button id="prev" aria-label="Previous complete hour">←</button><select id="win"></select>
<button id="next" aria-label="Next complete hour">→</button></div></div>
<div><label for="limit">Above</label><select id="limit">
<option value="2">2 °C</option><option value="4" selected>4 °C</option>
<option value="6">6 °C</option><option value="8">8 °C</option>
</select></div>
<button class="link" id="reset">Reset to first disagreement</button>
</div>
<div class="layout">
<section>
<div class="row"><h2>Sensor positions</h2><span id="count" class="muted"></span></div>
<p class="muted">Each cell counts readings above the limit. Toggle a position to include or exclude it.</p>
<div id="grid" role="group" aria-label="Sensor locations"></div>
<div class="row"><button class="link" id="all">Use all nine</button><button class="link" id="one">Use only the profile sensor</button></div>
<label for="profile">Temperature profile · °C</label>
<select id="profile"></select>
<table aria-label="Profile temperature at each offset" id="temps"></table>
<p class="hint" id="profileNote"></p>
</section>
<section>
<h2>Simulated credits</h2>
<p class="muted">A rule that flags at least three of six readings deducts 20,000 from 100,000 units. The flags need not be consecutive.</p>
<div class="account" id="cards"></div>
<table id="ticks" aria-label="Flags by sample time"></table>
<p id="verdict" role="status"></p>
<p class="hint" id="why"></p>
<p class="hint">These illustrative rules do not establish spoilage, fault, actual payments or farmer harm. Neither rule is a verified standard of fairness.</p>
</section>
</div>
<div id="summary" aria-live="polite"></div>
<footer>
<p id="initial"></p><p id="coverage"></p>
<p><b>Evidence limits.</b> Li et al. (2026) published aligned temperature data with interpolation.
This explorer uses non-overlapping six-row blocks with ten-minute spacing and 54 finite values.
Incomplete blocks are omitted. A complete block may still contain interpolated values. Time starts at the first published record and may include periods outside transit.
Threshold comparisons use the stored precision. Temperatures displayed below the grid are rounded.</p>
<p><a href="https://huggingface.co/datasets/NifferLi/cold-chain-strawberry-sensors">Li et al. · Strawberry data</a>
 · <a href="https://doi.org/10.1016/j.cie.2026.112240">Study</a>
 · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>
 · Adapted from Abdella et al. via Li et al. with temperatures rounded to five decimal places. All calculations run locally.</p>
</footer>
</main>
<script>
"use strict";
const data=__DATA__;
const $=id=>document.getElementById(id);
const names=Object.keys(data);
const positions=__POSITIONS__.map(s=>s.replace("_"," / "));
const ids=positions.map((_,i)=>i);
const windows=names.flatMap(s=>data[s].map(([t,rows],i)=>({s,i,t,rows})));
function evaluate(rows, active, limit){
  const hot=rows.map(row=>active.filter(i=>row[i]>limit).length);
  const any=hot.map(n=>n>0), majority=hot.map(n=>2*n>active.length);
  const nAny=any.filter(Boolean).length, nMajor=majority.filter(Boolean).length;
  return {hot,any,majority,nAny,nMajor,different:nAny>=3 && nMajor<3};
}
const first=windows.find(w=>evaluate(w.rows,ids,4).different);
const start=first||windows[0];
const elapsed=t=>Math.floor(t/60)+" h "+String(t%60).padStart(2,"0")+" m";
const option=(value,label)=>`<option value="${value}">${label}</option>`;
const heading='<tr><th scope="col">Minute</th>'+[0,10,20,30,40,50].map(t=>`<th scope="col">+${t}</th>`).join("")+"</tr>";
const row=(label,values,flag)=>`<tr><th scope="row">${label}</th>`+
 values.map((v,i)=>`<td class="${flag[i]?"on":""}">${v}</td>`).join("")+"</tr>";
function card(title,n) {
  return `<div class="card ${n>=3?"loss":""}"><span class="caps">${title}</span>
   <strong>${n>=3?"80,000":"100,000"}</strong><small>${n}/6 flagged · ${n>=3?"Deduction":"Full credit"}</small></div>`;
}
$("ship").innerHTML=names.map(s=>option(s,s)).join("");
$("profile").innerHTML=positions.map((p,i)=>option(i,p)).join("");
let active=ids.slice();
let grid="<span></span><span>Front</span><span>Middle</span><span>Rear</span>";
["Top","Middle","Bottom"].forEach((level,j)=>{
  grid+=`<span>${level}</span>`+[j,j+3,j+6].map(i=>`<button class="cell" id="s${i}"></button>`).join("");
});
$("grid").innerHTML=grid;
function render(){
  const list=data[$("ship").value], index=+$("win").value, limit=+$("limit").value;
  const rows=list[index][1], profile=+$("profile").value;
  const outcome=evaluate(rows,active,limit);
  $("prev").disabled=index===0;
  $("next").disabled=index===list.length-1;
  $("count").textContent=active.length+" of 9 selected";
  ids.forEach(i=>{
    const n=rows.filter(r=>r[i]>limit).length, b=$("s"+i), included=active.includes(i);
    b.setAttribute("aria-pressed",included);
    b.setAttribute("aria-label",positions[i]+", "+n+" of 6 above limit");
    b.setAttribute("aria-disabled",included && active.length===1);
    b.classList.toggle("hot",n>=3);
    b.innerHTML=`<b>${n} / 6</b><small>${included?"Selected":"Excluded"}</small>`;
  });
  $("temps").innerHTML=heading+row("°C",rows.map(r=>r[profile].toFixed(2)),rows.map(r=>r[profile]>limit));
  $("profileNote").textContent=active.includes(profile)?"This sensor is included.":"This sensor is excluded from both rules.";
  $("cards").innerHTML=card("Any sensor",outcome.nAny)+card("Strict majority",outcome.nMajor);
  const flags=(label,ticks)=>row(label,ticks.map(t=>t?"Yes":"–"),ticks);
  $("ticks").innerHTML=heading+row("Above",outcome.hot,outcome.any)+flags("Any",outcome.any)+flags("Majority",outcome.majority);
  $("verdict").textContent=outcome.different?"The rules differ by 20,000 units.":"Both rules give the same credit.";
  $("why").textContent=`At each sample, “any” needs one selected sensor above ${limit} °C. A strict majority needs ${Math.floor(active.length/2)+1} of ${active.length}. A reading at the limit does not count.`;
  const n=windows.filter(w=>evaluate(w.rows,active,limit).different).length;
  $("summary").innerHTML=`Across eligible shipments, these rules disagree in <strong>${n} of ${windows.length} complete windows (${(100*n/windows.length).toFixed(1)}%)</strong> with the current sensors and limit.`;
}
function show(s,i){
  $("ship").value=s;
  $("win").innerHTML=data[s].map(([t],k)=>option(k,elapsed(t))).join("");
  $("win").value=String(i);
  render();
}
function reset(){
  active=ids.slice();
  $("limit").value="4";
  $("profile").value=String(ids.find(i=>start.rows.some(r=>r[i]>4))??0);
  show(start.s,start.i);
}
ids.forEach(i=>$("s"+i).onclick=()=>{
  if (active.includes(i) && active.length===1) return;
  active=active.includes(i)?active.filter(k=>k!==i):active.concat(i);
  $("profile").value=String(i);
  render();
});
$("ship").onchange=()=>show($("ship").value,0);
$("win").onchange=$("limit").onchange=$("profile").onchange=render;
$("prev").onclick=()=>{$("win").selectedIndex--;render()};
$("next").onclick=()=>{$("win").selectedIndex++;render()};
$("all").onclick=()=>{active=ids.slice();render()};
$("one").onclick=()=>{active=[+$("profile").value];render()};
$("reset").onclick=reset;
$("coverage").textContent="Complete windows per shipment · "+["S1","S2","S3","S4","S5","S6"].map(s=>s+" ("+(data[s]?.length||0)+")").join(" · ")+". Only shipments with complete windows can be selected.";
$("initial").textContent=first?
 `The opening example is deliberately selected. It is the first complete window where the two rules disagree with all nine sensors at 4 °C (${start.s}, ${elapsed(start.t)}).`:
 "The opening example is the first complete window. No disagreements occur at the default settings.";
reset();
</script>
</html>
'''


def main():
    windows = complete_windows(ROOT / "data" / "strawberry.csv")
    page = PAGE.replace("__DATA__", json.dumps(windows, separators=(",", ":"), allow_nan=False))
    page = page.replace("__POSITIONS__", json.dumps(POSITIONS))
    path = ROOT / "results" / "explorer.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")
    print(f"Built {path.name} with {sum(map(len, windows.values()))} complete windows.")


if __name__ == "__main__":
    main()
