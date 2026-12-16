# -*- coding: utf-8 -*-
"""把 dashboard_data.json 注入单文件 HTML，生成可离线打开的驾驶舱。
作者：202364029-王晓珂"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
data = open(os.path.join(HERE,'dashboard_data.json'),encoding='utf-8').read()

TPL = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>禾木生活 · 销售经营分析驾驶舱</title>
<style>
  :root{
    --bg:#0f1724; --panel:#182338; --panel2:#1e2c44; --line:#2b3b55;
    --text:#e6edf7; --muted:#93a4bf; --accent:#4ea8de; --accent2:#7b8cff;
    --up:#ef5b5b; --down:#3fb37f; --warn:#f0b429;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);font-family:"Microsoft YaHei","PingFang SC",Arial,sans-serif;font-size:14px}
  #login{position:fixed;inset:0;background:radial-gradient(circle at 30% 20%,#1c2b45,#0b1018);display:flex;align-items:center;justify-content:center;z-index:100}
  .loginbox{width:360px;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:32px;box-shadow:0 20px 60px rgba(0,0,0,.5)}
  .loginbox h1{font-size:20px;margin:0 0 6px}
  .loginbox p{color:var(--muted);margin:0 0 22px;font-size:13px}
  .loginbox label{display:block;margin:14px 0 6px;color:var(--muted)}
  .loginbox input{width:100%;padding:10px 12px;border-radius:8px;border:1px solid var(--line);background:var(--panel2);color:var(--text);outline:none}
  .loginbox input:focus{border-color:var(--accent)}
  .loginbox button{width:100%;margin-top:20px;padding:11px;border:0;border-radius:8px;background:linear-gradient(90deg,var(--accent),var(--accent2));color:#fff;font-size:15px;cursor:pointer}
  .loginbox .hint{margin-top:14px;font-size:12px;color:var(--muted);line-height:1.7}
  .err{color:var(--up);margin-top:10px;font-size:13px}
  header{padding:18px 26px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}
  header h1{font-size:19px;margin:0}
  header .sub{color:var(--muted);font-size:12px;margin-top:4px}
  .badge{display:inline-block;padding:3px 9px;border-radius:20px;background:#24405f;color:#8fd0ff;font-size:12px;margin-left:8px}
  .wrap{padding:18px 26px 40px}
  .filters{display:flex;flex-wrap:wrap;gap:14px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-bottom:18px;align-items:flex-end}
  .fld{display:flex;flex-direction:column;gap:5px}
  .fld label{font-size:12px;color:var(--muted)}
  select{background:var(--panel2);color:var(--text);border:1px solid var(--line);border-radius:7px;padding:7px 10px;min-width:118px;font-size:13px}
  .btn{background:var(--panel2);color:var(--text);border:1px solid var(--line);border-radius:7px;padding:8px 14px;cursor:pointer;font-size:13px}
  .btn:hover{border-color:var(--accent)}
  .seg{display:flex;border:1px solid var(--line);border-radius:7px;overflow:hidden}
  .seg button{background:var(--panel2);color:var(--muted);border:0;padding:8px 14px;cursor:pointer;font-size:13px}
  .seg button.on{background:var(--accent);color:#fff}
  .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:18px}
  .kpi{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
  .kpi .t{color:var(--muted);font-size:12px}
  .kpi .v{font-size:25px;font-weight:700;margin-top:8px;letter-spacing:.5px}
  .kpi .d{font-size:12px;color:var(--muted);margin-top:6px}
  .grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
  .card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;min-width:0}
  .card h3{margin:0 0 4px;font-size:15px}
  .card .cap{color:var(--muted);font-size:11px;margin-bottom:10px}
  svg{width:100%;height:250px;display:block;overflow:visible}
  .full{grid-column:1/-1}
  table{width:100%;border-collapse:collapse;font-size:12px}
  th,td{padding:7px 9px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
  th{color:var(--muted);position:sticky;top:0;background:var(--panel);cursor:pointer}
  th:first-child,td:first-child,th.l,td.l{text-align:left}
  .tblwrap{max-height:340px;overflow:auto;border:1px solid var(--line);border-radius:8px}
  .pager{display:flex;gap:10px;align-items:center;margin-top:10px;color:var(--muted);font-size:12px}
  .lg{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--muted);margin-top:8px}
  .dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:middle}
  footer{color:var(--muted);font-size:11px;text-align:center;padding:20px}
  @media(max-width:900px){.grid{grid-template-columns:1fr}.kpis{grid-template-columns:repeat(2,1fr)}}
</style>
</head>
<body>
<div id="login">
  <div class="loginbox">
    <h1>禾木生活 · 经营驾驶舱</h1>
    <p>数据分析师工作台 · 教学演示登录</p>
    <label>学号 / 账号</label>
    <input id="u" value="202364029" autocomplete="off">
    <label>访问口令</label>
    <input id="pw" type="password" placeholder="请输入演示口令" autocomplete="off">
    <button onclick="doLogin()">登 录</button>
    <div class="err" id="err"></div>
    <div class="hint">演示口令：<b>hemu2026</b>（仅用于教学演示的前端访问控制，非真实身份认证）。<br>登录状态保存在本机浏览器，刷新后保持。</div>
  </div>
</div>

<div id="app" style="display:none">
<header>
  <div>
    <h1>禾木生活 · 销售经营分析驾驶舱 <span class="badge" id="verBadge">v1 初始口径</span></h1>
    <div class="sub">作者：202364029-王晓珂 ｜ 数据范围：<span id="rangeTxt"></span> ｜ 种子：20261015 ｜ 四类筛选联动 · 6图1表数据同源</div>
  </div>
  <div style="display:flex;gap:10px;align-items:center">
    <div class="seg"><button id="b1" class="on" onclick="setVer('v1')">v1 初始</button><button id="b2" onclick="setVer('v2')">v2 变更后</button></div>
    <button class="btn" onclick="logout()">退出</button>
  </div>
</header>
<div class="wrap">
  <div class="filters">
    <div class="fld"><label>起始月份</label><select id="fFrom"></select></div>
    <div class="fld"><label>结束月份</label><select id="fTo"></select></div>
    <div class="fld"><label>门店</label><select id="fStore"></select></div>
    <div class="fld"><label>渠道</label><select id="fChannel"></select></div>
    <div class="fld"><label>品类</label><select id="fCat"></select></div>
    <button class="btn" onclick="resetFilters()">重置</button>
    <div style="margin-left:auto;color:var(--muted);font-size:12px" id="sliceInfo"></div>
  </div>

  <div class="kpis">
    <div class="kpi"><div class="t">净销售额（元）</div><div class="v" id="kNet">—</div><div class="d" id="kNetD"></div></div>
    <div class="kpi"><div class="t">GMV 成交总额（元）</div><div class="v" id="kGmv">—</div><div class="d">含退款 · 不含取消</div></div>
    <div class="kpi"><div class="t">客单价（元/单）</div><div class="v" id="kAov">—</div><div class="d" id="kAovD"></div></div>
    <div class="kpi"><div class="t">退款率（金额口径 %）</div><div class="v" id="kRef">—</div><div class="d" id="kRefD"></div></div>
  </div>

  <div class="grid">
    <div class="card"><h3>图1 · 月度净销售额趋势</h3><div class="cap">口径：净销售额；按所选切片逐月汇总（元）</div><svg id="c1"></svg></div>
    <div class="card"><h3>图2 · 渠道净销售额对比</h3><div class="cap">口径：净销售额；按渠道汇总（元）</div><svg id="c2"></svg></div>
    <div class="card"><h3>图3 · 品类结构占比</h3><div class="cap">口径：净销售额占比；按品类汇总（%）</div><svg id="c3"></svg></div>
    <div class="card"><h3>图4 · 门店净销售额对比</h3><div class="cap">口径：净销售额；按门店汇总（元）</div><svg id="c4"></svg></div>
    <div class="card"><h3>图5 · 月度退款率趋势</h3><div class="cap">口径：退款金额 ÷ GMV ×100%；按所选切片</div><svg id="c5"></svg></div>
    <div class="card"><h3>图6 · 有效订单数与客单价</h3><div class="cap">柱：订单数（单）；线：客单价（元/单）</div><svg id="c6"></svg><div class="lg"><span><i class="dot" style="background:#4ea8de"></i>订单数</span><span><i class="dot" style="background:#f0b429"></i>客单价</span></div></div>
    <div class="card full"><h3>明细表 · 订单级明细（与图表同源）</h3><div class="cap">按当前筛选条件展示有效销售订单行；点击表头排序。金额单位：元</div>
      <div class="tblwrap"><table id="tbl"><thead><tr>
        <th class="l" onclick="sortBy(0)">月份</th><th class="l" onclick="sortBy(1)">门店</th><th class="l" onclick="sortBy(2)">渠道</th>
        <th class="l" onclick="sortBy(3)">品类</th><th class="l" onclick="sortBy(4)">订单号</th><th class="l" onclick="sortBy(5)">客户</th>
        <th onclick="sortBy(6)">实付</th><th onclick="sortBy(7)">成本</th><th onclick="sortBy(8)">件数</th>
      </tr></thead><tbody id="tbody"></tbody></table></div>
      <div class="pager"><button class="btn" onclick="prev()">上一页</button><span id="pageInfo"></span><button class="btn" onclick="next()">下一页</button><span id="rowInfo"></span></div>
    </div>
  </div>
</div>
<footer>数据均为模拟脱敏数据，仅用于课程分析，不构成投资建议或真实经营结论。｜ 202364029-王晓珂 · 《人工智能工具应用实践》期末大作业 题目C</footer>
</div>

<script>
const DATA = __DATA__;
const NS='http://www.w3.org/2000/svg';
let ver='v1', page=0, pageSize=60, sortCol=0, sortAsc=true, filteredDetail=[];
const $=id=>document.getElementById(id);

function doLogin(){
  if($('u').value.trim()==='202364029' && $('pw').value==='hemu2026'){
    sessionStorage.setItem('hemu_login','1'); showApp();
  }else{ $('err').textContent='账号或口令不正确，请重试。'; }
}
function showApp(){ $('login').style.display='none'; $('app').style.display='block'; init(); }
function logout(){ sessionStorage.removeItem('hemu_login'); location.reload(); }
if(sessionStorage.getItem('hemu_login')==='1') showApp();

function uniq(arr){return [...new Set(arr)].sort();}
function fillSel(el,vals,allLabel){ el.innerHTML='<option value="__ALL__">'+allLabel+'</option>'+vals.map(v=>'<option value="'+v+'">'+v+'</option>').join(''); }
function months(){ return uniq(DATA.cube_v1.map(r=>r[0]).concat(DATA.cube_v2.map(r=>r[0]))); }
function init(){
  const ms=months();
  fillSel($('fFrom'),ms,'全部起始'); fillSel($('fTo'),ms,'全部结束');
  $('fFrom').value=ms[0]; $('fTo').value=ms[ms.length-1];
  fillSel($('fStore'),uniq(Object.keys(DATA.store_names)),'全部门店');
  setVer('v1');
}
function setVer(v){
  ver=v; $('b1').className=v==='v1'?'on':''; $('b2').className=v==='v2'?'on':'';
  $('verBadge').textContent = v==='v1'?'v1 初始口径':'v2 变更后（含增量+退款回溯）';
  $('rangeTxt').textContent = v==='v1'?DATA.meta.v1_range:DATA.meta.v2_range;
  fillSel($('fChannel'),uniq(DATA['channels_'+v]),'全部渠道');
  fillSel($('fCat'),uniq(DATA.categories),'全部品类');
  render();
}
function resetFilters(){
  const ms=months(); $('fFrom').value=ms[0]; $('fTo').value=ms[ms.length-1];
  $('fStore').value='__ALL__'; $('fChannel').value='__ALL__'; $('fCat').value='__ALL__'; render();
}
['fFrom','fTo','fStore','fChannel','fCat'].forEach(id=>$(id).addEventListener('change',()=>{page=0;render();}));

function getCube(){
  const from=$('fFrom').value, to=$('fTo').value, st=$('fStore').value, ch=$('fChannel').value, ca=$('fCat').value;
  const rows=DATA['cube_'+ver].filter(r=>{
    if(from!=='__ALL__' && r[0]<from) return false;
    if(to!=='__ALL__' && r[0]>to) return false;
    if(st!=='__ALL__' && r[1]!==st) return false;
    if(ch!=='__ALL__' && r[2]!==ch) return false;
    if(ca!=='__ALL__' && r[3]!==ca) return false;
    return true;
  });
  return rows;
}
function getDetail(){
  const from=$('fFrom').value, to=$('fTo').value, st=$('fStore').value, ch=$('fChannel').value, ca=$('fCat').value;
  return DATA.detail.filter(r=>{
    if(from!=='__ALL__' && r[0]<from) return false;
    if(to!=='__ALL__' && r[0]>to) return false;
    if(st!=='__ALL__' && r[1]!==st) return false;
    if(ch!=='__ALL__' && r[2]!==ch) return false;
    if(ca!=='__ALL__' && r[3]!==ca) return false;
    return true;
  });
}
function fmt(n){return Number(n).toLocaleString('zh-CN',{maximumFractionDigits:0});}
function render(){
  const rows=getCube();
  let net=0,gmv=0,ref=0,orders=0,cost=0,qty=0;
  rows.forEach(r=>{net+=r[4];orders+=r[5];gmv+=r[6];ref+=r[7];qty+=r[8];cost+=r[9];});
  const aov = orders? net/orders:0, refr = gmv? ref/gmv*100:0;
  $('kNet').textContent=fmt(net); $('kGmv').textContent=fmt(gmv);
  $('kAov').textContent=aov.toFixed(2); $('kRef').textContent=refr.toFixed(2)+'%';
  $('kNetD').textContent='毛利率 '+((net-cost)/net*100).toFixed(1)+'% ｜ 销量 '+fmt(qty)+' 件';
  $('kAovD').textContent='有效订单 '+fmt(orders)+' 单（去重）';
  $('kRefD').textContent='退款额 '+fmt(ref)+' 元';
  $('sliceInfo').textContent='当前切片：'+rows.length+' 个数据单元 ｜ 门店 '+(stName($('fStore').value))+' ｜ 渠道 '+chName($('fChannel').value);

  // 图1 月度趋势
  const byM={}; rows.forEach(r=>{byM[r[0]]=(byM[r[0]]||0)+r[4];});
  const mKeys=Object.keys(byM).sort();
  lineChart($('c1'), mKeys, mKeys.map(k=>byM[k]), '#4ea8de', '元');
  // 图2 渠道
  const byC={}; rows.forEach(r=>{byC[r[2]]=(byC[r[2]]||0)+r[4];});
  barChart($('c2'), Object.keys(byC).sort(), Object.keys(byC).sort().map(k=>byC[k]), ['#4ea8de','#7b8cff','#45c4b0','#f0b429'],'元');
  // 图3 品类占比
  const byCat={}; rows.forEach(r=>{byCat[r[3]]=(byCat[r[3]]||0)+r[4];});
  donut($('c3'), byCat);
  // 图4 门店
  const byS={}; rows.forEach(r=>{byS[r[1]]=(byS[r[1]]||0)+r[4];});
  const sKeys=Object.keys(byS).sort();
  barChart($('c4'), sKeys.map(k=>DATA.store_names[k]||k), sKeys.map(k=>byS[k]), ['#4ea8de'],'元');
  // 图5 退款率趋势
  const gm={},rf={}; rows.forEach(r=>{gm[r[0]]=(gm[r[0]]||0)+r[6];rf[r[0]]=(rf[r[0]]||0)+r[7];});
  lineChart($('c5'), mKeys, mKeys.map(k=>gm[k]?(rf[k]/gm[k]*100):0), '#ef5b5b','%');
  // 图6 订单数+客单价
  const om={},on={}; rows.forEach(r=>{om[r[0]]=(om[r[0]]||0)+r[4];on[r[0]]=(on[r[0]]||0)+r[5];});
  comboChart($('c6'), mKeys, mKeys.map(k=>on[k]), mKeys.map(k=>on[k]?om[k]/on[k]:0));
  // 明细
  filteredDetail=getDetail();
  filteredDetail.sort((a,b)=> (a[sortCol]>b[sortCol]?1:-1)*(sortAsc?1:-1));
  renderTable();
}
function stName(v){return v==='__ALL__'?'全部门店':(DATA.store_names[v]||v);}
function chName(v){return v==='__ALL__'?'全部渠道':v;}

function svgEl(t,a){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e;}
function txt(svg,x,y,s,o){o=o||{};const t=svgEl('text',{x,y,fill:o.fill||'#93a4bf','font-size':o.size||11,'text-anchor':o.anchor||'start'});t.textContent=s;svg.appendChild(t);return t;}
function axes(svg,W,H,pad,max,unit){
  for(let i=0;i<=4;i++){
    const y=pad.t+(H-pad.t-pad.b)*i/4, val=max*(1-i/4);
    svg.appendChild(svgEl('line',{x1:pad.l,y1:y,x2:W-pad.r,y2:y,stroke:'#2b3b55','stroke-dasharray':i===4?'0':'3 4'}));
    txt(svg,pad.l-6,y+4,(unit==='%'?(val.toFixed(1)+'%'):fmt(val)),{anchor:'end',size:10});
  }
}
function niceMax(v){if(v<=0)return 1;const e=Math.pow(10,Math.floor(Math.log10(v)));const n=v/e;const m=n<=1?1:n<=2?2:n<=5?5:10;return m*e;}
function lineChart(el,labels,vals,color,unit){
  el.innerHTML='';const W=el.clientWidth||520,H=250,pad={l:58,r:14,t:14,b:46};
  const max=niceMax(Math.max(...vals,0)*1.05);
  axes(el,W,H,pad,max,unit);
  const xw=(W-pad.l-pad.r)/Math.max(labels.length-1,1);
  const pts=vals.map((v,i)=>[pad.l+i*xw, pad.t+(H-pad.t-pad.b)*(1-v/max)]);
  const d=pts.map((p,i)=>(i?'L':'M')+p[0]+' '+p[1]).join(' ');
  el.appendChild(svgEl('path',{d,fill:'none',stroke:color,'stroke-width':2.5,'stroke-linejoin':'round'}));
  pts.forEach((p,i)=>{el.appendChild(svgEl('circle',{cx:p[0],cy:p[1],r:2.5,fill:color}));
    if(i%Math.ceil(labels.length/6)===0||i===labels.length-1) txt(el,p[0],H-14,labels[i].slice(2),{anchor:'middle',size:10});});
}
function barChart(el,labels,vals,colors,unit){
  el.innerHTML='';const W=el.clientWidth||520,H=250,pad={l:58,r:14,t:14,b:42};
  const max=niceMax(Math.max(...vals,0)*1.05);
  axes(el,W,H,pad,max,unit);
  const bw=(W-pad.l-pad.r)/labels.length*0.6, step=(W-pad.l-pad.r)/labels.length;
  labels.forEach((lab,i)=>{
    const h=(H-pad.t-pad.b)*(vals[i]/max), x=pad.l+step*i+(step-bw)/2, y=H-pad.b-h;
    el.appendChild(svgEl('rect',{x,y,width:bw,height:h,fill:colors[i%colors.length],rx:3}));
    txt(el,x+bw/2,y-4,fmt(vals[i]),{anchor:'middle',size:10,fill:'#e6edf7'});
    txt(el,x+bw/2,H-12,lab.length>5?lab.slice(0,5):lab,{anchor:'middle',size:10});
  });
}
function donut(el,obj){
  el.innerHTML='';const W=el.clientWidth||520,H=250,cx=W/2,cy=H/2,R=88,r=52;
  const entries=Object.entries(obj).sort((a,b)=>b[1]-a[1]);const total=entries.reduce((s,e)=>s+e[1],0)||1;
  const cols=['#4ea8de','#7b8cff','#45c4b0','#f0b429','#ef5b5b','#a78bfa','#38bdf8','#94a3b8'];
  let ang=-Math.PI/2;
  entries.forEach((e,i)=>{
    const a2=ang+e[1]/total*Math.PI*2;
    const p1=[cx+R*Math.cos(ang),cy+R*Math.sin(ang)],p2=[cx+R*Math.cos(a2),cy+R*Math.sin(a2)];
    const q1=[cx+r*Math.cos(a2),cy+r*Math.sin(a2)],q2=[cx+r*Math.cos(ang),cy+r*Math.sin(ang)];
    const large=(a2-ang)>Math.PI?1:0;
    el.appendChild(svgEl('path',{d:`M${p1} A${R} ${R} 0 ${large} 1 ${p2} L${q1} A${r} ${r} 0 ${large} 0 ${q2} Z`,fill:cols[i%cols.length],stroke:'#182338','stroke-width':2}));
    ang=a2;
  });
  txt(el,cx,cy-2,'净销售额',{anchor:'middle',size:12,fill:'#93a4bf'});
  txt(el,cx,cy+18,fmt(total),{anchor:'middle',size:15,fill:'#e6edf7'});
  entries.slice(0,4).forEach((e,i)=>{txt(el,12,26+i*18,(i<3?'● ':'… ')+e[0]+' '+(e[1]/total*100).toFixed(1)+'%',{size:11,fill:cols[i%cols.length]});});
}
function comboChart(el,labels,bars,lines){
  el.innerHTML='';const W=el.clientWidth||520,H=250,pad={l:58,r:48,t:14,b:46};
  const bmax=niceMax(Math.max(...bars,0)*1.05), lmax=niceMax(Math.max(...lines,0)*1.15);
  axes(el,W,H,pad,bmax,'单');
  for(let i=0;i<=4;i++){const y=pad.t+(H-pad.t-pad.b)*i/4;txt(el,W-pad.r+6,y+4,(lmax*(1-i/4)).toFixed(0),{size:10,fill:'#f0b429'});}
  const step=(W-pad.l-pad.r)/labels.length, bw=step*0.55;
  const pts=lines.map((v,i)=>[pad.l+step*i+step/2, pad.t+(H-pad.t-pad.b)*(1-v/lmax)]);
  labels.forEach((lab,i)=>{
    const h=(H-pad.t-pad.b)*(bars[i]/bmax),x=pad.l+step*i+(step-bw)/2;
    el.appendChild(svgEl('rect',{x,y:H-pad.b-h,width:bw,height:h,fill:'#4ea8de',rx:2}));
    if(i%Math.ceil(labels.length/6)===0||i===labels.length-1) txt(el,pad.l+step*i+step/2,H-14,lab.slice(2),{anchor:'middle',size:10});
  });
  el.appendChild(svgEl('path',{d:pts.map((p,i)=>(i?'L':'M')+p[0]+' '+p[1]).join(' '),fill:'none',stroke:'#f0b429','stroke-width':2.5}));
  pts.forEach(p=>el.appendChild(svgEl('circle',{cx:p[0],cy:p[1],r:2.5,fill:'#f0b429'})));
}
function sortBy(c){if(sortCol===c)sortAsc=!sortAsc;else{sortCol=c;sortAsc=true;}render();}
function renderTable(){
  const total=filteredDetail.length,pages=Math.max(1,Math.ceil(total/pageSize));
  page=Math.min(page,pages-1);
  const sl=filteredDetail.slice(page*pageSize,(page+1)*pageSize);
  $('tbody').innerHTML=sl.map(r=>'<tr>'+
    '<td class="l">'+r[0]+'</td><td class="l">'+(DATA.store_names[r[1]]||r[1])+'</td><td class="l">'+r[2]+'</td><td class="l">'+r[3]+'</td>'+
    '<td class="l">'+r[4]+'</td><td class="l">'+(r[5]||'访客')+'</td><td>'+r[6].toFixed(2)+'</td><td>'+r[7].toFixed(2)+'</td><td>'+r[8]+'</td></tr>').join('');
  $('pageInfo').textContent='第 '+(page+1)+' / '+pages+' 页';
  $('rowInfo').textContent='共 '+fmt(total)+' 行明细';
}
function prev(){if(page>0){page--;renderTable();}}
function next(){page++;renderTable();}
window.addEventListener('resize',()=>{if($('app').style.display!=='none')render();});
</script>
</body>
</html>'''

out = TPL.replace('__DATA__', data)
path = os.path.join(HERE, 'index.html')
open(path,'w',encoding='utf-8').write(out)
print('驾驶舱已生成:', path, round(len(out)/1024),'KB')
