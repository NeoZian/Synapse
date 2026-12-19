"""Single-file OFFLINE interactive dashboard (bundled Plotly.js, no server or CDN)."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import plotly.offline as po
from research_core import (synthetic_study,kpi_table,group_summary,effect_table,
    KPI_META,consistency_factor)
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research_outputs'/'Interactive_Research_Dashboard.html'
df=synthetic_study(240,20271122)
kpi=kpi_table(df)
summary=group_summary(df)
effects=effect_table(df)
cf=consistency_factor(synthetic_study(240,20271222),df)
script=po.get_plotlyjs()
payload=json.dumps({
 'data':json.loads(df.to_json(orient='records')),
 'kpis':json.loads(kpi.to_json(orient='records')),
 'summary':json.loads(summary.to_json(orient='records')),
 'effects':effects.to_dict(orient='records'),
 'cf_components':cf['components'].to_dict(orient='records'),
 'meta':[[k,name,desc,unit] for k,name,desc,unit,col in KPI_META]
},separators=(',',':'),allow_nan=False)
content=r'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Synapse | Offline Interactive Research Dashboard</title>
<style>
:root{font-family:Inter,Arial,sans-serif;color:#153657;background:#f6f9fd}body{margin:0}header{background:linear-gradient(110deg,#0d3568,#1365a6);color:white;padding:25px max(20px,calc((100vw - 1300px)/2))}header h1{margin:0;font-size:2rem}header p{margin:8px 0}nav{position:sticky;top:0;z-index:5;background:white;padding:14px 5%;display:flex;gap:22px;overflow:auto;box-shadow:0 2px 12px #12426326}nav a{color:#185c96;text-decoration:none;white-space:nowrap;font-weight:600}main{max-width:1360px;margin:auto;padding:18px 20px}section{background:white;border:1px solid #dfe9f3;border-radius:13px;margin:22px 0;padding:20px;box-shadow:0 1px 7px #1e3c5e16}h2{color:#153f72}.warning{background:#fff1e9;border:2px solid #de9172;padding:15px;border-radius:9px;color:#8b3e28;font-weight:700}select{padding:10px;min-width:210px;margin:10px 15px 10px 0;border:1px solid #b2cce0;border-radius:8px;background:white}label{font-weight:700}.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}.tile{border:1px solid #d9e7f3;border-radius:12px;padding:17px;background:#f9fcff}.tile strong{font-size:2rem;color:#0d5eab;display:block}.tile small{color:#617992}.plots{display:grid;grid-template-columns:1fr 1fr;gap:14px}.chart{min-height:340px;border:1px solid #e2eaf3;border-radius:12px}table{width:100%;border-collapse:collapse;font-size:.87rem}th,td{padding:8px;text-align:left;border-bottom:1px solid #e6edf4}th{background:#eff5fc;position:sticky;top:52px}.tablewrap{max-height:540px;overflow:auto}code{background:#edf3fa;padding:3px 5px;border-radius:4px}footer{background:#123e6b;color:white;text-align:center;padding:23px}@media(max-width:920px){.plots{grid-template-columns:1fr}header h1{font-size:1.55rem}}
</style></head><body><header><h1>Project Synapse · Interactive Research Dashboard</h1><p>Two 12-week courses | 480 fictional learners | 15 KPIs | Comparative analytics | CF diagnostics</p></header>
<nav><a href="#filters">Explore</a><a href="#visuals">Charts</a><a href="#kpis">15 KPIs</a><a href="#tables">Research tables</a><a href="#cf">Consistency Factor</a><a href="#workflow">Workflow</a></nav>
<main><div class="warning">SYNTHETIC DATA ONLY · The data generator intentionally creates an expected +8 percentage-point adaptive gain advantage. No chart, p-value, effect size or CF here demonstrates real educational effectiveness or real-data consistency.</div>
<section id="filters"><h2>Explore both courses and experimental arms</h2><label>Course <select id="course"><option value="ALL">Both courses</option><option value="PYTHON">Programming Skills by Python</option><option value="BIS">Business Information System &amp; Management</option></select></label>
<label>Study arm <select id="arm"><option value="ALL">Both arms</option><option value="adaptive">Adaptive</option><option value="control">Conventional control</option></select></label>
<div class="stats"><div class="tile"><strong id="n">480</strong><small>Fictional records</small></div><div class="tile"><strong id="gain">–</strong><small>Mean pre/post gain (pp)</small></div><div class="tile"><strong id="finish">–</strong><small>Mean module completion</small></div><div class="tile"><strong id="sat">–</strong><small>Mean satisfaction /5</small></div></div></section>
<section id="visuals"><h2>Comparative interactive figures</h2><div class="plots"><div id="prepost" class="chart"></div><div id="gains" class="chart"></div><div id="weekly" class="chart"></div><div id="scatter" class="chart"></div></div></section>
<section id="kpis"><h2>Fifteen KPI measurement framework</h2><p>Choose an indicator to compare it by course and arm. Control-group recommendation uptake is <em>undefined</em> because the control group received no recommendations.</p><label>Indicator <select id="kpi"></select></label><div id="kpichart" class="chart"></div><div class="tablewrap"><table><thead><tr><th>Course</th><th>Arm</th><th>KPI</th><th>Indicator</th><th>Value</th><th>Unit</th><th>Definition</th></tr></thead><tbody id="kpitbody"></tbody></table></div></section>
<section id="tables"><h2>Tables for software/methods demonstration</h2><h3>Table 1. Synthetic descriptive outcomes</h3><div class="tablewrap"><table id="summary"></table></div><h3>Table 2. Simulated gain contrasts, Welch interval and effect size</h3><div class="tablewrap"><table id="effects"></table></div></section>
<section id="cf"><h2>Consistency Factor — internal reference only</h2><p><strong>Proposed CF = 100 × (40% marginals + 35% pairwise relationships + 25% subgroup patterns)</strong>. The weights are project-specific, not a published standard CF. The following chart compares two separately seeded <strong>synthetic datasets</strong> made by the same generator; it is <strong>NOT a real-world fidelity score</strong>.</p><div id="cfplot" class="chart"></div><p>For valid real-reference CF, collect a separate and representative real dataset under ethical governance, align schemas and sampling, then test statistical marginals, relationships, subgroup patterns, downstream TSTR utility, privacy and fairness. This static offline dashboard contains no real student data.</p></section>
<section id="workflow"><h2>Suggested study workflow</h2><ol><li>Review and educator-approve all assessment items, teaching resources and outcome tests.</li><li>Use Python/Streamlit Research Studio to change fictional sample sizes and random seeds; this HTML view is a fixed reproducible reference scenario.</li><li>Compare 15 KPIs and figures under both course filters; do not equate user clicks with knowledge retention.</li><li>Inspect independent real-data CF in the running Streamlit application when a lawful reference becomes available; do not fabricate a real reference.</li><li>For a true Q1 journal submission, obtain ethics approval, prespecify the primary endpoint, randomise learners appropriately, use validated parallel tests and preregister an intention-to-treat analysis.</li><li>Deploy the FastAPI LMS only after institutional privacy, security, SSO, accessibility, recovery and performance checks.</li></ol></section></main><footer>Project Synapse V2 · Locally generated interactive HTML · Simulated findings are not human-study evidence</footer>
<script>__PLOTLY__</script><script>
const INPUT=__DATA__;
const arms=['adaptive','control'];const colors={adaptive:'#0759a8',control:'#e4a443'};
const f=(x)=>Number.isFinite(x)?x.toFixed(2):'N/A';
const group=(arr,key)=>Array.from(new Set(arr.map(v=>v[key])));
const val=(p)=>p ? p.value : null;
function table(node,rows,keys){let html='<thead><tr>'+keys.map(k=>'<th>'+k+'</th>').join('')+'</tr></thead><tbody>';
 for(const r of rows)html+='<tr>'+keys.map(k=>'<td>'+String(r[k]??'—')+'</td>').join('')+'</tr>';document.querySelector(node).innerHTML=html+'</tbody>'}
function repaint(){
 const course=document.getElementById('course').value, arm=document.getElementById('arm').value,kpi=document.getElementById('kpi').value;
 const data=INPUT.data.filter(r=>(course==='ALL'||r.course_id===course)&&(arm==='ALL'||r.arm===arm));
 const codes=course==='ALL'?['PYTHON','BIS']:[course];const activeArms=arm==='ALL'?arms:[arm];
 document.getElementById('n').textContent=data.length;
 const avg=(key)=>data.length?data.reduce((sum,r)=>sum+(r[key]??0),0)/data.length:0;
 document.getElementById('gain').textContent=f(avg('gain'));
 document.getElementById('finish').textContent=f(avg('completion_pct'))+'%';
 document.getElementById('sat').textContent=f(avg('satisfaction'));
 const prepost=[],gains=[],weekly=[],scatter=[];
 for(const a of activeArms){
  let xs=[],pre=[],post=[],week=[],gainData=[],px=[],py=[],ident=[];
  for(const c of codes){
    const sub=data.filter(x=>x.course_id===c&&x.arm===a);if(!sub.length)continue;
    xs.push(c);pre.push(sub.reduce((s,x)=>s+x.pre,0)/sub.length);post.push(sub.reduce((s,x)=>s+x.post,0)/sub.length);
    for(const x of sub){gainData.push(x.gain);px.push(x.pre);py.push(x.post);ident.push(c+' / '+x.learner_id)}
    week.push({course:c,series:Array.from({length:12},(_,i)=>sub.reduce((s,x)=>s+x['week_'+String(i+1).padStart(2,'0')+'_events'],0)/sub.length)});
  }
  prepost.push({type:'bar',x:xs,y:pre,name:a+' pre',marker:{color:colors[a],opacity:.35}});
  prepost.push({type:'bar',x:xs,y:post,name:a+' post',marker:{color:colors[a]}});
  gains.push({type:'box',y:gainData,name:a,marker:{color:colors[a]},boxpoints:'outliers'});
  scatter.push({type:'scattergl',mode:'markers',x:px,y:py,text:ident,name:a,marker:{color:colors[a],size:5,opacity:.5}});
  for(const w of week)weekly.push({type:'scatter',mode:'lines+markers',x:Array.from({length:12},(_,i)=>i+1),y:w.series,name:w.course+' / '+a,line:{color:colors[a],dash:w.course==='BIS'?'dash':'solid'}})
 }
 const base={margin:{t:60,b:55,l:65,r:25},paper_bgcolor:'white',plot_bgcolor:'white',font:{family:'Arial',size:12},legend:{orientation:'h',y:-.2}};
 Plotly.react('prepost',prepost,{...base,barmode:'group',title:{text:'Pre/post mean scores · synthetic'},yaxis:{title:'Mean score %',range:[0,100]}},{responsive:true,displaylogo:false});
 Plotly.react('gains',gains,{...base,title:{text:'Learning gain distribution'},yaxis:{title:'Post − pre (pp)'}},{responsive:true,displaylogo:false});
 Plotly.react('weekly',weekly,{...base,title:{text:'Weekly engagement'},xaxis:{title:'Course week',dtick:1},yaxis:{title:'Events per learner'}},{responsive:true,displaylogo:false});
 Plotly.react('scatter',scatter,{...base,title:{text:'Pre/post student-level pattern'},xaxis:{title:'Baseline %',range:[0,100]},yaxis:{title:'Endline %',range:[0,100]}},{responsive:true,displaylogo:false});
 let sel=INPUT.kpis.filter(r=>r.kpi===kpi&&(course==='ALL'||r.course_id===course)&&(arm==='ALL'||r.arm===arm));
 const bars=activeArms.map(a=>({type:'bar',name:a,x:codes,y:codes.map(c=>{const match=sel.find(r=>r.course_id===c&&r.arm===a);return match?match.value:null}),marker:{color:colors[a]}}));
 const meta=INPUT.meta.find(r=>r[0]===kpi);
 Plotly.react('kpichart',bars,{...base,barmode:'group',title:{text:meta[1]+' — '+meta[2]},yaxis:{title:meta[3]}},{responsive:true,displaylogo:false});
 const tableData=INPUT.kpis.filter(r=>(course==='ALL'||r.course_id===course)&&(arm==='ALL'||r.arm===arm));
 document.getElementById('kpitbody').innerHTML=tableData.map(r=>`<tr><td>${r.course_id}</td><td>${r.arm}</td><td>${r.kpi}</td><td>${r.name}</td><td>${r.value??'N/A'}</td><td>${r.unit}</td><td>${r.definition}</td></tr>`).join('');
}
const sel=document.getElementById('kpi');for(const a of INPUT.meta){let option=document.createElement('option');option.value=a[0];option.textContent=a[0]+' · '+a[1];sel.appendChild(option)}
for(const id of ['course','arm','kpi'])document.getElementById(id).addEventListener('change',repaint);
const roundEntries=rows=>rows.map(r=>Object.fromEntries(Object.entries(r).map(([k,v])=>[k,typeof v==='number'?Number(v.toFixed(3)):v])));
table('#summary',roundEntries(INPUT.summary),['course_id','arm','n','pre_mean','post_mean','gain_mean','retention_mean','completion_mean','satisfaction_mean','dropout_pct']);
table('#effects',roundEntries(INPUT.effects),['course_id','n_adaptive','n_control','difference_pp','ci_low','ci_high','welch_p','cohen_d','caveat']);
Plotly.newPlot('cfplot',[{type:'bar',x:INPUT.cf_components.map(x=>x.score_0_100),y:INPUT.cf_components.map(x=>x.component),orientation:'h',marker:{color:['#1383a0','#4b9d84','#ad73cb']}}],
 {title:'Simulated reference check, NOT external CF',margin:{l:260,r:60,t:70,b:60},xaxis:{title:'Similarity (0–100)',range:[0,100]}},{responsive:true,displaylogo:false});
repaint();
</script></body></html>'''
content=content.replace('__PLOTLY__',script).replace('__DATA__',payload)
OUT.write_text(content,encoding='utf-8')
print('Offline HTML created:',OUT,'bytes',OUT.stat().st_size)
