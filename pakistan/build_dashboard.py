"""Generate one self-contained HTML file from the published analysis tables."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def render():
    data = {}
    for name in ('sensitivity', 'reports', 'candidates'):
        with (ROOT / (name + '.csv')).open(encoding='utf-8', newline='') as stream:
            data[name] = list(csv.DictReader(stream))
    encoded = json.dumps(data, separators=(',', ':')).replace('<', r'\u003c')
    return PAGE.replace('@@DATA@@', encoded)


PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'">
<title>Pakistan • Flood and dengue report matching</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ed;color:#153538;font:1rem/1.55 system-ui,sans-serif}
main{width:min(980px,94%);margin:2rem auto}header{background:#113d40;color:white;padding:clamp(1.2rem,4vw,2.6rem);border-radius:16px 16px 0 0}
h1{font:normal clamp(2rem,5vw,3.2rem)/1.1 Georgia,serif;margin:.7rem 0}header p{max-width:68ch;margin-bottom:0}
small{letter-spacing:.13em;font-weight:700;color:#b9ead6}form,section,footer{padding:1.4rem;background:white;border-bottom:1px solid #d5dfda}
form,.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:1rem}
form{background:#e2eee8}label,h2,caption{font-weight:700}select{font:inherit;color:inherit;padding:.6rem;background:white;width:100%;margin-top:.35rem;border:1px solid #557371;border-radius:6px;min-height:44px}
:focus-visible{outline:3px solid #ab430b;outline-offset:3px}h2,caption{font-size:1.22rem;margin:0 0 .7rem;text-align:left}
.stats b{display:block;font: bold 2rem Georgia;color:#075d58}#summary{border-left:4px solid #b55623;padding:.45rem 1rem;background:#fff5e6}
.line{display:grid;grid-template-columns:4rem 1fr 8rem;align-items:center;margin:.55rem 0;gap:.6rem}
.track{height:1rem;background:#edf0ed;border-radius:3px}i{display:block;height:100%;background:#687b82;border-radius:3px}
.chosen i{background:#007566}.chosen{font-weight:bold}.outside i{background:repeating-linear-gradient(45deg,#909a9b 0 2px,#e6ebeb 2px 6px)}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:.55rem;border-bottom:1px solid #d4dfdc}
th:first-child{text-align:left}thead,tfoot{background:#eaf3ef}a{color:#005d66}footer{font-size:.94rem}p:last-child{margin-bottom:0}
@media(max-width:550px){section,footer,form{padding:.8rem}th,td{font-size:.85rem;padding:.4rem .1rem;overflow-wrap:anywhere}table{table-layout:fixed}.line{grid-template-columns:3.5rem 1fr 6rem;font-size:.85rem}.stats{grid-template-columns:1fr 1fr}}
</style>
<main><header><small>PAKISTAN &nbsp; / &nbsp; SEPTEMBER 2022</small>
<h1>Flood reports and dengue counts</h1>
<p>How many provinces can we compare? Change the matching rules to see why more reports can produce duplicate rows.</p></header>
<noscript>Enable JavaScript locally for interactive results. The September 16 report falls six days before the WHO cutoff. Three provinces qualify with a seven-day window and harmonised labels.</noscript>
<form aria-label="Report matching rules">
<label>Maximum gap<select id="days"></select></label>
<label>WHO reference date<select id="clock"><option value="cutoff">22 Sep · case cutoff</option><option value="issue">13 Oct · publication</option></select></label>
<label>Province names<select id="geo"><option value="crosswalk">Expand KP</option><option value="literal">Exact spelling only</option></select></label>
</form>
<section><div role="status" aria-atomic="true"><div class="stats">
<div>Eligible pairs<b id="pairs"></b></div><div>Provinces retained<b id="areas"></b></div><div>Selected report<b id="chosen"></b></div></div>
<p id="summary"></p></div>
<h2>Days from each NDMA report to the chosen WHO date</h2>
<div id="bars"></div>
<p>Each bar uses the same 0–36 day scale. A report qualifies at or below the selected limit. Each province keeps its closest qualifying report.</p>
</section>
<section>
<table><caption>Counts in retained provinces</caption><thead><tr><th scope="col">Province</th><th scope="col">People affected by floods</th><th scope="col">Confirmed dengue cases</th></tr></thead>
<tbody id="body"></tbody><tfoot id="total"></tfoot></table>
<p id="note"></p>
<p>WHO combines Punjab with Islamabad, so Punjab is excluded. AJ&amp;K and GB have no separate WHO counts. Blank coverage cannot be interpreted as zero cases.</p>
</section>
<footer><h2>Sources and limits</h2>
<p>NDMA reported identical affected populations on three dates. The dates indicate when reports appeared. Actual assessment dates remain unknown. WHO counts cover 1 January through 22 September 2022, including months before flooding. Publication timing is a diagnostic only.</p>
<p>These snapshots cannot establish a trend, causation or individual risk. The two columns refer to different populations. Do not divide one by the other.</p>
<p>Original publications (internet required) · <span id="sources"></span></p>
<p>Nabila Irshad · Environmental science portfolio · ChatGPT built the visualisation and tests. The analysis uses 56 precomputed scenarios and runs offline.</p></footer></main>
<script>
'use strict';
const data=@@DATA@@;
const el=id=>document.getElementById(id);
const fmt=x=>Number(x).toLocaleString('en-US');
const date=x=>Number(x.slice(-2))+' Sep';
for(const n of new Set(data.sensitivity.map(r=>r.max_days))) el('days').add(new Option(n+' days',n));
el('days').value='14';
const reports=data.reports.filter(r=>r.metric==='affected_people');
for(const r of [...reports,data.reports.find(r=>r.report==='WHO414R')]){
 const a=document.createElement('a');
 a.href=r.url;a.textContent=r.report==='WHO414R'?'WHO DON414':r.report+' ('+date(r.cutoff)+')';
 el('sources').append(a,'  ');
}
function draw(){
 const days=+el('days').value,clock=el('clock').value,geo=el('geo').value;
 const result=data.sensitivity.find(r=>r.clock===clock&&r.geography===geo&&+r.max_days===days);
 const keep=data.candidates.filter(r=>r.flood_report===result.chosen_report&&r.decision==='keep'&&(geo==='crosswalk'||r.area===r.who_area));
 const chosen=reports.find(r=>r.report===result.chosen_report);
 el('pairs').textContent=result.candidate_pairs;
 el('areas').textContent=result.retained_areas;
 el('chosen').textContent=chosen?date(chosen.cutoff):'None';
 const extra=+result.candidate_pairs-keep.length;
 el('summary').textContent=chosen?(extra?extra+' repeated pairs removed. Each province contributes once.':'One eligible report per retained province.'):'No reports qualify. Try at least '+(clock==='issue'?27:6)+' days.';
 el('bars').replaceChildren();
 for(const r of reports){
  const gap=+data.candidates.find(c=>c.flood_report===r.report)[clock+'_days'];
  const line=document.createElement('div');
  line.className='line '+(r===chosen?'chosen':gap>days?'outside':'earlier');
  const track=document.createElement('div'),bar=document.createElement('i');
  track.className='track';track.setAttribute('aria-hidden','true');bar.style.width=100*gap/36+'%';track.append(bar);
  line.append(date(r.cutoff),track,gap+' d · '+(r===chosen?'Selected':gap>days?'Outside':'Earlier'));
  el('bars').append(line);
 }
 el('body').replaceChildren();el('total').replaceChildren();
 function row(id,label,r){
  const tr=el(id).insertRow(),th=document.createElement('th');
  th.scope='row';th.textContent=label;tr.append(th);
  for(const key of ['affected_people','confirmed_cases'])tr.insertCell().textContent=fmt(r[key]);
 }
 for(const r of keep)row('body',r.who_area,r);
 if(keep.length)row('total','Total',result);
 else{const cell=el('body').insertRow().insertCell();cell.colSpan=3;cell.textContent='No comparable rows for these settings.'}
 el('note').textContent=geo==='literal'?'Exact spelling excludes KP because WHO uses Khyber Pakhtunkhwa.':'KP is matched to Khyber Pakhtunkhwa before applying the date rule.';
}
document.querySelector('form').addEventListener('change',draw);draw();
</script></html>
"""

if __name__ == '__main__':
    (ROOT / 'dashboard.html').write_text(render(), encoding='utf-8')
