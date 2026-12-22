"""Run after train.py to refresh the portable dashboard."""
from pathlib import Path
from app import fields, models
import json
html = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Watershed · Flood and landslide risk</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eff4f2;color:#133b38;font:16px/1.55 system-ui}
header{background:#103d3a;color:white;padding:36px 0;border-bottom:5px solid #7cd4bd}
main,section{width:min(94%,1000px);margin:auto}small{letter-spacing:2px;color:#a1ead8;font-weight:700}
h1{font:clamp(28px,5vw,46px) Georgia;margin:12px 0}nav{display:flex;gap:10px;flex-wrap:wrap;margin:24px 0}
button,input{font:inherit;color:inherit;border:1px solid #b4cbc6;background:white;border-radius:9px;padding:9px 14px}
button{cursor:pointer}button:hover,button:last-child{background:#156258;color:white}
div,form{display:grid;grid-template-columns:1fr 1fr;gap:16px}
form,article,details{background:white;padding:22px;border-radius:14px}
label{font-size:14px;font-weight:600}input{width:100%;margin:6px 0;font-size:18px}
input[type=range]{accent-color:#156258;padding:0}aside{display:grid;gap:16px}
article{border-left:5px solid var(--color);color:var(--color)}h2{margin:0;font-size:21px}
strong{font-size:36px}b{float:right}meter{width:100%;height:24px}details{margin:20px 0}summary{cursor:pointer}
@media(max-width:740px){div{grid-template-columns:1fr}form{padding:13px;gap:10px}}
</style>
<header><section><small>WATERSHED / SCENARIO LAB</small><h1>Flood &amp; landslide risk</h1>
Next 24 hours · Synthetic data only · Never use for emergency decisions</section></header>
<main><nav><button onclick="preset([100,80,105,25,8000,.75])">Default example</button>
<button onclick="preset([12,35,40,10,4000,.45])">Dry day</button>
<button onclick="preset([140,90,125,5,9000,.85])">High river</button>
<button onclick="preset([125,95,55,48,7000,.9])">Steep hillside</button>
<button onclick="save()">Download results ↓</button></nav>
<div><form id=controls onsubmit="return false"></form><aside id=results aria-live=polite></aside></div>
<details open><summary>How to read the results</summary><p>Move a slider or type a number to update both predictions. Change population to see how exposure affects risk while the event probabilities stay the same.</p>
Risk index = probability × population ÷ 10,000 × vulnerability × 100. Moderate begins at 15 and high at 40. These illustrative bands do not predict casualties. The two events can occur together.</details>
<details><summary>Training and evaluation</summary>Two logistic regression models trained on 10,950 simulated site-days in 2022 and tested on 10,950 in 2023 at the same 30 fictional sites. No live weather or location data is used. All calculations run on this device.</details></main>
<script>
const fields=FIELDS, models=MODELS;
const form=document.querySelector('form'), output=document.querySelector('aside');
function calculate(x){
 const rows=[];
 for(const [name,m] of Object.entries(models)){
 let z=m.bias;
 for(const [k,w] of Object.entries(m.weights))z+=x[k]*w;
 const p=1/(1+Math.exp(-z)), risk=+(100*p*x.population/10000*x.vulnerability).toFixed(2);
 rows.push([name,p,risk,risk>=40?'High':risk>=15?'Moderate':'Low']);
 }
 return rows;
}
function preset(values){
 form.innerHTML='';
 Object.entries(fields).forEach(([key,[title,min,max,step]],i)=>{
 const label=document.createElement('label');
 label.textContent=title;
 const num=document.createElement('input'),range=document.createElement('input');
 Object.assign(num,{type:'number',name:key,min,max,step,required:true,value:values[i]});
 Object.assign(range,{type:'range',min,max,step,value:values[i]});
 range.setAttribute('aria-label',title);
 num.oninput=()=>{range.value=num.value;render()};
 range.oninput=()=>{num.value=range.value;render()};
 label.append(num);form.append(label);label.after(range);label.style.alignSelf='center';
 });
 render();
}
function read(){return Object.fromEntries([...new FormData(form)].map(([k,v])=>[k,+v]))}
function render(){
 if(!form.checkValidity()){output.textContent='Enter a valid value in each field.';return}
 output.innerHTML=calculate(read()).map(([name,p,risk,level],i)=>
 '<article style="--color:'+(i?'#8e5026':'#106182')+'"><h2>'+(i?'Landslide':'Flood')+'</h2><strong>'+(p*100).toFixed(1)+'%</strong> event probability<br><b>'+level+'</b>Risk index · '+risk.toFixed(2)+' / 100<meter min="0" max="100" value="'+risk+'" aria-label="'+name+' risk"></meter></article>').join('');
}
function save(){
 if(!form.reportValidity())return;
 const x=read(),csv=['synthetic,'+Object.keys(x).join(',')+',hazard,probability,risk_index,level',...calculate(x).map(row=>[true,...Object.values(x),...row].join(','))].join('\\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='synthetic-risk.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
preset(Object.values(fields).map(a=>a[4]));
</script></html>"""
Path('Dashboard.html').write_text(html.replace('FIELDS',json.dumps(fields)).replace('MODELS',json.dumps(models)))
