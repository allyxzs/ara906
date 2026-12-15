"""Bancada de oficina do ARA 906 — UI-objeto (HTML/CSS/JS inline, sem CDN)."""
from __future__ import annotations

import json

from .core import demo


def pagina() -> str:
    d = demo()
    dados = json.dumps({
        "grade": d["grade"], "caminho": d["rota"]["caminho"],
        "pid": d["pid_serie"], "alvoPid": d["pid"]["alvo"],
    })
    return """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 906 — Robótica · bancada de oficina</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#2b2118;color:#f3e5cf;
font-family:Georgia,'Times New Roman',serif}
.bancada{max-width:1080px;margin:0 auto;padding:22px 18px 40px;
background:repeating-linear-gradient(90deg,#4a3421 0 118px,#43301e 118px 120px);
border-left:14px solid #332416;border-right:14px solid #332416;min-height:100vh}
.placa{background:#1d1710;border:2px solid #c9973f;border-radius:6px;
padding:14px 20px;text-align:center;box-shadow:0 4px 0 #140f09}
.placa h1{margin:0;font-size:30px;letter-spacing:3px;color:#f0c569}
.placa p{margin:4px 0 0;font-style:italic;color:#d8c49a}
.aviso{background:#f7e8b0;color:#5a4300;border:2px dashed #b8860b;border-radius:4px;
padding:8px 14px;margin:16px 0;font-family:monospace;font-size:13px;text-align:center}
.quadro{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media(max-width:760px){.quadro{grid-template-columns:1fr}}
.pegboard{background:#6b4a2a;background-image:radial-gradient(#3d2a16 2.2px,transparent 2.6px);
background-size:26px 26px;border:6px solid #332416;border-radius:8px;padding:16px}
.folha{background:#fdf6e0;color:#33302a;border-radius:3px;padding:14px 16px;
box-shadow:0 3px 8px rgba(0,0,0,.45);transform:rotate(-.4deg)}
.folha h2{margin:0 0 8px;font-size:18px;border-bottom:2px solid #c9973f;padding-bottom:5px}
label{font-family:monospace;font-size:13px;display:block;margin:8px 0 2px}
input[type=range]{width:100%;accent-color:#b3541e}
.leitura{font-family:monospace;font-size:14px;background:#efe3c2;border:1px solid #c9b078;
padding:8px 10px;border-radius:3px;white-space:pre-wrap}
button{background:#b3541e;color:#fff8ea;border:2px solid #7c3811;border-radius:20px;
padding:7px 18px;font-family:Georgia,serif;font-size:15px;cursor:pointer;margin-top:10px}
button:hover{background:#c96427}
svg{display:block;margin:0 auto}
.rodape{text-align:center;color:#d8c49a;font-style:italic;margin-top:22px;font-size:14px}
</style></head><body><div class="bancada">
<div class="placa"><h1>ARA 906 · ROBÓTICA</h1>
<p>percepção, planejamento e controle — na bancada da oficina</p></div>
<div class="aviso">⚠ ROBÔ SIMULADO (modelo de brinquedo): nenhum hardware, nenhum sensor real — só matemática local.</div>
<div class="quadro">
<section class="pegboard"><div class="folha">
<h2>🦾 Braço articulado de 2 elos</h2>
<svg id="braco" width="330" height="300" viewBox="-170 -170 340 320">
<circle cx="0" cy="0" r="150" fill="none" stroke="#c9b078" stroke-dasharray="4 5"/>
<circle cx="0" cy="0" r="30" fill="none" stroke="#c9b078" stroke-dasharray="4 5"/>
<line x1="-160" y1="140" x2="160" y2="140" stroke="#8a6d3b" stroke-width="3"/>
<g id="elos"></g></svg>
<label>junta do ombro θ₁: <span id="v1">35°</span></label>
<input type="range" id="t1" min="-90" max="150" value="35">
<label>junta do cotovelo θ₂: <span id="v2">-55°</span></label>
<input type="range" id="t2" min="-150" max="150" value="-55">
<p class="leitura" id="leituraBraco"></p>
</div></section>
<section class="pegboard"><div class="folha">
<h2>🧭 Rota A* na grade de obstáculos</h2>
<svg id="grade" width="320" height="280"></svg>
<p class="leitura" id="leituraRota"></p>
<button id="animar">▶ andar a rota</button>
</div></section>
<section class="pegboard"><div class="folha">
<h2>🎛️ Controle PID (planta simulada)</h2>
<svg id="pid" width="340" height="200"></svg>
<label>Kp <span id="vkp">3.00</span></label><input type="range" id="kp" min="0" max="600" value="300">
<label>Ki <span id="vki">1.50</span></label><input type="range" id="ki" min="0" max="300" value="150">
<label>Kd <span id="vkd">0.20</span></label><input type="range" id="kd" min="0" max="100" value="20">
<p class="leitura" id="leituraPid"></p>
</div></section>
<section class="pegboard"><div class="folha">
<h2>📋 Ficha da bancada</h2>
<p>Cinemática direta/inversa de braço planar, busca A* com heurística
Manhattan e PID discreto sobre planta de primeira ordem — os três
clássicos da robótica, rodando 100% na sua máquina.</p>
<p class="leitura" id="ficha"></p>
</div></section>
</div>
<p class="rodape">ARA 906 · local e privado · 127.0.0.1:9060 · nada sai desta bancada</p>
</div>
<script>
const D=__DADOS__, L1=3, L2=2, ESC=30;
const $=id=>document.getElementById(id);
function desenhaBraco(){
  const t1=+$('t1').value, t2=+$('t2').value;
  $('v1').textContent=t1+'°'; $('v2').textContent=t2+'°';
  fetch('/api/braco?t1='+t1+'&t2='+t2).then(r=>r.json()).then(d=>{
    const [cx,cy]=d.cotovelo,[px,py]=d.ponta;
    $('elos').innerHTML=
     `<line x1="0" y1="0" x2="${cx*ESC}" y2="${-cy*ESC}" stroke="#b3541e" stroke-width="13" stroke-linecap="round"/>`+
     `<line x1="${cx*ESC}" y1="${-cy*ESC}" x2="${px*ESC}" y2="${-py*ESC}" stroke="#2e6f6a" stroke-width="11" stroke-linecap="round"/>`+
     `<circle cx="0" cy="0" r="13" fill="#33302a"/><circle cx="0" cy="0" r="5" fill="#f0c569"/>`+
     `<circle cx="${cx*ESC}" cy="${-cy*ESC}" r="10" fill="#33302a"/><circle cx="${cx*ESC}" cy="${-cy*ESC}" r="4" fill="#f0c569"/>`+
     `<circle cx="${px*ESC}" cy="${-py*ESC}" r="8" fill="#c9973f" stroke="#33302a" stroke-width="2"/>`;
    $('leituraBraco').textContent=
     `cotovelo (${cx.toFixed(3)}, ${cy.toFixed(3)})\\nponta    (${px.toFixed(3)}, ${py.toFixed(3)})  alcance 1..5`;
  });
}
$('t1').oninput=desenhaBraco; $('t2').oninput=desenhaBraco;
function desenhaGrade(passo){
  const g=D.grade, cel=40; let s='';
  g.forEach((linha,r)=>{[...linha].forEach((ch,c)=>{
    const cor=ch==='#'?'#5a4632':ch==='S'?'#2e6f6a':ch==='G'?'#b3541e':'#efe3c2';
    s+=`<rect x="${c*cel}" y="${r*cel}" width="${cel-2}" height="${cel-2}" rx="4" fill="${cor}"/>`;
    if(ch==='S'||ch==='G')s+=`<text x="${c*cel+19}" y="${r*cel+26}" text-anchor="middle" fill="#fff8ea" font-family="monospace" font-size="18">${ch}</text>`;
  });});
  const pts=D.caminho.slice(0,passo).map(([r,c])=>`${c*cel+19},${r*cel+19}`).join(' ');
  if(pts)s+=`<polyline points="${pts}" fill="none" stroke="#c9973f" stroke-width="5" stroke-linejoin="round"/>`;
  const rob=D.caminho[Math.min(passo-1,D.caminho.length-1)];
  if(rob)s+=`<circle cx="${rob[1]*cel+19}" cy="${rob[0]*cel+19}" r="11" fill="#33302a"/><circle cx="${rob[1]*cel+15}" cy="${rob[0]*cel+16}" r="3" fill="#f0c569"/><circle cx="${rob[1]*cel+23}" cy="${rob[0]*cel+16}" r="3" fill="#f0c569"/>`;
  $('grade').innerHTML=s;
}
desenhaGrade(D.caminho.length);
$('leituraRota').textContent=`custo ótimo ${D.caminho.length-1} passos · ${D.caminho.length} células`;
$('animar').onclick=()=>{let i=1;const t=setInterval(()=>{desenhaGrade(i++);if(i>D.caminho.length)clearInterval(t);},220);};
function desenhaPid(){
  const kp=$('kp').value/100,ki=$('ki').value/100,kd=$('kd').value/100;
  $('vkp').textContent=kp.toFixed(2);$('vki').textContent=ki.toFixed(2);$('vkd').textContent=kd.toFixed(2);
  fetch(`/api/pid?kp=${kp}&ki=${ki}&kd=${kd}`).then(r=>r.json()).then(d=>{
    const W=340,H=200,max=14;
    const pts=d.serie.map((v,i)=>`${(i/(d.serie.length-1))*W},${H-8-(v/max)*(H-24)}`).join(' ');
    const ya=H-8-(d.alvo/max)*(H-24);
    $('pid').innerHTML=`<line x1="0" y1="${ya}" x2="${W}" y2="${ya}" stroke="#b3541e" stroke-dasharray="6 4"/>`+
     `<text x="6" y="${ya-6}" font-family="monospace" font-size="12" fill="#b3541e">alvo ${d.alvo}</text>`+
     `<polyline points="${pts}" fill="none" stroke="#2e6f6a" stroke-width="3"/>`;
    $('leituraPid').textContent=
     `final ${d.final.toFixed(3)} · pico ${d.pico.toFixed(3)} · sobressinal ${d.sobressinal_pct.toFixed(1)}% · acomoda em ${d.acomodacao_s.toFixed(1)}s`;
  });
}
['kp','ki','kd'].forEach(id=>$(id).oninput=desenhaPid);
fetch('/api/demo').then(r=>r.json()).then(d=>{
  $('ficha').textContent=
   `demo: ponta (${d.braco.ponta[0].toFixed(3)}, ${d.braco.ponta[1].toFixed(3)})\\n`+
   `inversa p/ (3,2): θ=(${d.inversa.angulos[0].toFixed(2)}°, ${d.inversa.angulos[1].toFixed(2)}°)\\n`+
   `A*: custo ${d.rota.custo}, ${d.rota.expandidos} nós expandidos\\n`+
   `PID: final ${d.pid.final.toFixed(3)} (alvo ${d.pid.alvo})`;
});
desenhaBraco(); desenhaPid();
</script></body></html>""".replace("__DADOS__", dados)
