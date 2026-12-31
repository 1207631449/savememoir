"use strict";
const book = JSON.parse(document.querySelector("#data").textContent);
const {meta:m, fact_ledger:f, farm_map:farm} = book;
let zh = m.language === "zh";
let mode = "story";
let slideIndex = 0;
let slidesMeta = [];
let wheelLock = 0;
let touchY = null;
const t = (cn,en) => zh ? cn : en;
const $ = sel => document.querySelector(sel);
const fmt = n => Number(n).toLocaleString("en-US");
const main = $("main");
const reducedMotion = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
document.title = m.world_name + " · SaveMemoir";
document.body.dataset.theme = book.theme;

function el(parent, tag, text="", cls="") {
  const n=document.createElement(tag);
  if(cls) n.className=cls;
  if(text!=="") n.textContent=text;
  parent.append(n);
  return n;
}
function btn(parent,label,click,cls="") {
  const b=el(parent,"button",label,cls===true?"active":cls||"");
  b.type="button";
  b.onclick=click;
  return b;
}
function svg(p,tag,attrs={},text="") {
  const n=document.createElementNS("http://www.w3.org/2000/svg",tag);
  Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,v));
  if(text!=="") n.textContent=text;
  p.append(n);
  return n;
}
function interactive(node,fn,label,tab=true) {
  node.setAttribute("role","button");
  if(tab) node.setAttribute("tabindex",0);
  node.setAttribute("aria-label",label);
  node.onclick=fn;
  node.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();fn();}};
  svg(node,"title",{},label);
}
function section(id,title,number,short) {
  const link=el($("nav"),"a",short);
  link.href="#"+id;
  const s=el(main,"section");
  s.id=id;
  el(s,"small","✦　"+number+"　/　SAVE MEMOIR");
  el(s,"h2",title);
  return s;
}
function tags(p,items) {
  if(!items||!items.length) return;
  const row=el(p,"div","","tags");
  items.forEach(v=>el(row,"span",v));
}
function meter(p,value,max) {
  const bar=el(p,"progress");
  bar.max=max;
  bar.value=value;
}
function choices(p,items,fn) {
  const bar=el(p,"div","","controls");
  items.forEach(([label,key],i)=>btn(bar,label,e=>{
    for(const b of bar.children) b.classList.toggle("active",b===e.currentTarget);
    fn(key);
  },!i));
  return bar;
}
function openPhoto(pic) {
  $("dialog img").src=pic.rel_path;
  $("dialog p").textContent=(pic.date_label?pic.date_label+"　":"")+(pic.caption||pic.filename);
  $("dialog").showModal();
}
function animateCounter(node,target,decimals=0,suffix="") {
  const formatVal=v=>(decimals?v.toFixed(decimals):fmt(Math.round(v)))+suffix;
  if(reducedMotion()||!target) {node.textContent=formatVal(target);return;}
  const start=performance.now(),dur=680;
  function step(now) {
    const k=Math.min(1,(now-start)/dur);
    const eased=1-Math.pow(1-k,3);
    node.textContent=formatVal(target*eased);
    if(k<1) requestAnimationFrame(step);
    else node.textContent=formatVal(target);
  }
  requestAnimationFrame(step);
}
function printAsBook() {
  if(mode==="story") {
    mode="book";
    render();
    setTimeout(()=>window.print(),80);
  } else {
    window.print();
  }
}

// Original linocut valley frontispiece built from layered ridges and furrows.
function valley(p) {
  const art=svg(p,"svg",{viewBox:"0 0 1000 275",class:"valley","aria-hidden":true});
  const path=(d,fill,stroke="none",width=1)=>svg(art,"path",{d,fill,stroke,"stroke-width":width});
  const green="#23564d",dark="#153d39",gold="#ddad5c",cream="#ffebbb";
  svg(art,"circle",{cx:675,cy:100,r:76,fill:"#ee965e"});
  for(let i=0;i<28;i++) {
    const a=i*Math.PI/27;
    path("M"+(675+85*Math.cos(a))+" "+(100-85*Math.sin(a))+"l"+(19*Math.cos(a))+" "+(-19*Math.sin(a)),"none",gold);
  }
  path("M0 130L95 64 155 99 276 42 352 103 415 72 555 148 753 80 788 91 896 20 1000 78V275H0Z","#b7b897");
  path("M0 72Q180 178 310 116T601 146Q855 94 1000 56V275H0Z","#739383");
  path("M0 124Q270 82 565 179Q783 103 1000 134V275H0Z","#c8b96e");
  path("M0 164Q323 100 1000 249V275H0Z","#7f995b");
  for(let i=0;i<20;i++) path("M"+(i*58-95)+" 280 Q"+(i*30+211)+" 186 458 156","none",cream,2);
  path("M531 155Q849 116 1000 175V280H670Q886 215 531 155",gold);
  for(let i=0;i<10;i++) path("M"+(675+i*48)+" 280 Q"+(890+i*31)+" 206 552 154","none",cream,2);
  for(const [x,y,h] of [[90,175,105],[132,169,67],[350,155,76],[389,151,104],[555,160,55],[587,161,90],[831,142,85],[862,146,120],[900,153,97]]) {
    path("M"+x+" "+(y-h)+"q-40 "+h+" 0 "+h+"q40 0 0 -"+h,green);
    path("M"+x+" "+(y-h*.7)+"v"+(h*.78),"none",dark,3);
  }
  path("M426 154V115L454 83H513L544 115V154Z",cream);
  path("M454 83H516L550 117H483Z","#b34e32");
  path("M422 117L454 83 483 117H547M426 117V154H544V117","none",dark,4);
  path("M445 155V128H461V155M496 128h10v12h-10M519 128h10v12h-10",dark);
  path("M0 189Q130 163 437 275H0M1000 160Q880 197 761 275H1000",green);
  for(let i=0;i<115;i++){
    const x=(i*229)%1000,y=274-(i*13)%58;
    if(x<160||x>902) path("M"+x+" "+y+"q-9 -21 3 -9q8 -16 -3 9",gold);
  }
  for(let i=0;i<4;i++) path("M"+(450+38*i)+" "+(27+i%3*13)+"q7 -3 12 4q4 -7 12 -6","none",green,2);
}

/* ====== Reusable Interactive Widgets (Shared by Story & Book Modes) ====== */
function renderGrowthChart(parent, compact=false) {
  const points=book.snapshots;
  if(points.length<2) return null;
  const panel=el(parent,"article","",compact?"hero-chart-box":"panel");
  if(!compact) el(panel,"h3",t("岁月的刻度","Seasons of growth"));
  const draw=key=>{
    plot.replaceChildren();
    const max=Math.max(1,...points.map(p=>p[key]));
    const coords=points.map((p,i)=>[60+600*i/(points.length-1),166-p[key]*130/max]);
    for(let y=36;y<=166;y+=32.5) svg(plot,"path",{d:"M40 "+y+"h640",stroke:"var(--rule)"});
    svg(plot,"polyline",{points:coords.map(c=>c.join(",")).join(" "),fill:"none",stroke:"var(--accent)","stroke-width":3});
    points.forEach((p,i)=>{
      const [x,y]=coords[i];
      const dot=svg(plot,"circle",{cx:x,cy:y,r:7,fill:"var(--green)"});
      const show=()=>info.textContent=p.label+"　·　"+fmt(p.money_total)+" G　·　"+p.building_count+t(" 座建筑"," buildings")+"　·　"+p.animal_count+t(" 只动物"," animals");
      interactive(dot,show,p.label);
      dot.onmouseenter=show;
      if(i===points.length-1) show();
      if(points.length<=6||i===0||i===points.length-1) {
        svg(plot,"text",{x,y:y-13},fmt(p[key]));
        svg(plot,"text",{x,y:192},p.label);
      }
    });
  };
  choices(panel,[[t("财富","Earnings"),"money_total"],[t("建筑","Buildings"),"building_count"],[t("动物","Animals"),"animal_count"]],draw);
  const plot=svg(panel,"svg",{viewBox:"0 0 720 212",class:"chart"});
  const info=el(panel,"small");
  draw("money_total");
  return panel;
}

function renderEventList(parent, events) {
  const list=el(parent,"div","","events");
  for(const e of events) {
    const item=el(list,"div");
    el(item,"small",e.date_label);
    el(item,"b",e.title);
    if(e.summary) el(item,"span",e.category==="snapshot"?[e.facts.earnings,e.facts.buildings+t(" 座建筑"," buildings"),e.facts.animals+t(" 只动物"," animals")].join(" · "):e.summary);
  }
  return list;
}

function renderFarmWidget(parent, showTags=true) {
  const layers={building:"building",crop:"crop",hoedirt:"crop",tree:"tree",fruit_tree:"tree",grass:"tree",machine:"machine",chest:"machine",sprinkler:"machine",floor:"floor",clump:"floor"};
  const bar=choices(parent,[[t("全部","All"),""],[t("建筑","Buildings"),"building"],[t("作物","Crops"),"crop"],[t("林木","Trees"),"tree"],[t("加工","Machines"),"machine"],[t("步道","Paths"),"floor"]],key=>{
    for(const g of plot.querySelectorAll("[data-layer]")) g.style.display=!key||g.dataset.layer===key?"":"none";
  });
  let zoom=1;
  const scale=v=>{zoom=Math.min(5,Math.max(1,v));plot.style.width=zoom*100+"%";};
  btn(bar,"＋",()=>scale(zoom*1.5));btn(bar,"−",()=>scale(zoom/1.5));
  btn(bar,t("重置","Reset"),()=>scale(1));
  const row=el(parent,"div","","split");
  const viewport=el(row,"div","","viewport story-scroll");
  const {width:w,height:h,min_x:x0,min_y:y0}=farm;
  const plot=svg(viewport,"svg",{viewBox:[x0-1,y0-1,w+2,h+2].join(" "),class:"map"});
  const card=el(row,"aside","","story-scroll");
  svg(plot,"path",{d:"M"+x0+" "+(h+y0-7)+"q12 -6 21 3t30 2v5H"+x0+"Z",fill:"#85b4ac"});
  const counts=Object.create(null);
  for(const item of farm.tiles) counts[item.label]=(counts[item.label]||0)+1;
  const colors={crop:"#ab622f",floor:"#e6d2ad",hoedirt:"#ab783e",tree:"#28644a",grass:"#739c50",fruit_tree:"#568437",machine:"#9c4b27",sprinkler:"#6f6990",chest:"#673623",clump:"#868273"};
  let activeGroup=null;
  function detail(item,group=null) {
    if(activeGroup) activeGroup.classList.remove("selected");
    activeGroup=group;
    if(activeGroup) activeGroup.classList.add("selected");
    card.replaceChildren();
    el(card,"small","X "+item.x+"　 Y "+item.y);
    el(card,"h3",item.display_name||item.label);
    if(item.animals) {
      el(card,"p",item.w+" × "+item.h+(item.under_construction?t(" · 建造中"," · Under construction"):""));
      for(const a of item.animals) el(card,"div",a.name+"　"+a.hearts.toFixed(1)+" ♥");
    } else {
      el(card,"p",t("全场同类","Total on map")+" × "+counts[item.label]);
      if(item.detail) el(card,"small","ID · "+item.detail);
    }
  }
  const preferred=farm.buildings.find(b=>b.animals.length)||farm.buildings.find(b=>b.building_type!=="Shipping Bin")||farm.buildings[0]||farm.tiles[0];
  let firstGroup=null;
  for(const item of [...farm.tiles,...farm.buildings]) {
    const {x,y,kind:k}=item;
    const g=svg(plot,"g",{"data-layer":layers[k]||"building",transform:"translate("+x+" "+y+")"});
    if(item===preferred) firstGroup=g;
    const rect=(x,y,width,height,fill,rx=.1)=>svg(g,"rect",{x,y,width,height,fill,rx});
    const dot=(cx,cy,r,fill)=>svg(g,"circle",{cx,cy,r,fill});
    if(!k) {
      rect(0,0,item.w,item.h,"#f7dc9c");
      if(item.building_type==="Fish Pond"){
        rect(.2,.2,item.w-.4,item.h-.4,"#6daca6",.6);
        for(let i=1;i<item.h&&i<32;i++) rect(item.w*.22,i,item.w*.5,.09,"#c6e3cd");
      } else {
        const glass=item.building_type==="Greenhouse";
        rect(0,0,item.w,item.h*.46,item.under_construction?"#999777":glass?"#7caf9c":"#b65737");
        rect(.02,item.h*.43,item.w-.04,.13,"#84432e");
        for(let i=.4;i<item.w-.2&&i<60;i+=.7) rect(i,.05,.08,item.h*.38,glass?"#dceadb":"#ce7552");
        rect(item.w*.4,item.h*.65,item.w*.2,item.h*.35,"#634532");
        for(const i of [.16,.74]) rect(item.w*i,item.h*.61,item.w*.11,item.h*.2,"#496960");
      }
      svg(g,"text",{x:item.w/2,y:item.h+.99,"font-size":1.13,"paint-order":"stroke",stroke:"#e8e3aa","stroke-width":.25},item.display_name);
    } else if(k==="tree"||k==="fruit_tree") {
      rect(.34,.3,.32,1,"#714531");dot(.5,.1,.95,colors[k]);dot(.25,-.2,.49,"#89a64a");
      if(k==="fruit_tree") dot(.8,.3,.23,"#f39a45");
    } else {
      rect(.02,.02,.96,.96,colors[k]);
      if(k==="crop"){dot(.5,.5,.4,"#6a913c");dot(.44,.38,.19,"#ffdc74");}
      if(k==="machine") rect(.19,.24,.62,.25,"#e3aa54");
      if(k==="sprinkler") dot(.5,.5,.32,"#b2f5f0");
    }
    interactive(g,()=>detail(item,g),(item.display_name||item.label)+" · "+x+","+y,!k);
    g.onmouseenter=()=>detail(item,g);
  }
  if(preferred) detail(preferred,firstGroup);
  if(showTags) tags(parent,Object.entries(farm.layer_counts).map(([k,v])=>(zh?({building:"建筑",crop:"作物",tree:"树木",fruit_tree:"果树",machine:"加工",sprinkler:"洒水器",chest:"箱子",floor:"步道",grass:"草地",hoedirt:"耕地",clump:"障碍物"})[k]||k:k)+" · "+v));
}

function renderSkyWidget(parent, withRoster=true) {
  const row=el(parent,"div","","split");
  const plot=svg(row,"svg",{viewBox:"-360 -360 720 720",class:"sky"});
  const card=el(row,"aside","","story-scroll");
  const groups=["spouse","inner","friend","acquaintance"];
  const all=book.relationships;
  const nodes=new Map();
  function show(n) {
    nodes.forEach((g,key)=>g.classList.toggle("selected",key===n));
    card.replaceChildren();
    el(card,"small",n.role+" · "+n.status);
    el(card,"h3",n.display_name);
    meter(card,n.hearts,n.max_hearts);
    el(card,"p",n.commentary);
    el(card,"div",n.hearts+" / "+n.max_hearts+" ♥　·　"+n.points+" pt");
    if(n.wedding_date) el(card,"p","♡ "+n.wedding_date);
    el(card,"p",t("本周礼物","Gifts this week")+" × "+n.gifts_this_week);
  }
  const wires=svg(plot,"g");
  groups.forEach((tier,i)=>{
    const r=64+71*i;
    svg(wires,"circle",{r,stroke:"#c3ad73","stroke-dasharray":"2 6",fill:"none"});
    const list=all.filter(n=>n.tier===tier);
    list.forEach((n,j)=>{
      const a=2*Math.PI*j/list.length+i*.37-Math.PI/2;
      const x=r*Math.cos(a),y=r*Math.sin(a);
      svg(wires,"line",{x2:x,y2:y,stroke:"#efd497",opacity:.36,"stroke-width":.5+n.hearts*.17});
      const g=svg(plot,"g",{transform:"translate("+x+" "+y+")"});
      nodes.set(n,g);
      svg(g,"circle",{r:10+n.hearts,fill:"#fbd990",opacity:.13});
      svg(g,"circle",{r:4+n.hearts*.45,fill:i?"#efcb80":"#f69078"});
      const dense=list.length>16;
      const ly=dense?(j%2?23:-12):24;
      svg(g,"text",{y:ly,"font-size":dense?10.5:Math.min(13.5,Math.max(10.5,r*5/list.length/3))},n.display_name);
      interactive(g,()=>show(n),n.display_name);
    });
  });
  svg(plot,"circle",{r:22,fill:"#eeb66e"});
  svg(plot,"text",{y:5,style:"fill:#243742"},m.protagonist);
  if(all.length) show(all[0]);
  if(withRoster) {
    tags(parent,zh?["Ⅰ 伴侣 / 室友","Ⅱ 挚友 ≥ 8 ♥","Ⅲ 好友 4–7 ♥","Ⅳ 相识 < 4 ♥"]:["Ⅰ Partners","Ⅱ Close ≥ 8 ♥","Ⅲ Friends 4–7 ♥","Ⅳ Acquaintances < 4 ♥"]);
    choices(parent,[[t("全部","All"),0],[t("伴侣与挚友","Closest"),1],[t("可攻略角色","Romanceable"),2]],filter);
    const list=el(parent,"div","","grid");
    function filter(key) {
      list.replaceChildren();
      all.filter(n=>!key||(key===1?groups.indexOf(n.tier)<2:n.romanceable)).forEach(n=>{
        const b=btn(list,n.display_name+"　"+n.hearts+" ♥",()=>{show(n);card.scrollIntoView({block:"center"});});
        meter(b,n.hearts,n.max_hearts);
      });
    }
    filter(0);
  }
}

function renderRings(parent, cls="grid") {
  const rings=el(parent,"div","",cls);
  for(const [name,value,max] of [[t("博物馆发现","Museum finds"),book.collection_summary.museum||0,95],[t("矿井","Mines"),Math.min(120,f.deepest_mine),120],[t("估算完美度","Estimated progress"),f.perfection_estimate,100]]) {
    const cell=el(rings,"div","","ring");
    const ring=svg(cell,"svg",{viewBox:"0 0 120 112"});
    for(const color of ["var(--rule)","var(--accent)"]) svg(ring,"circle",{cx:60,cy:56,r:44,fill:"none",stroke:color,"stroke-width":6,pathLength:100,"stroke-dasharray":color==="var(--rule)"?"100 0":Math.min(100,value*100/max)+" 100",transform:"rotate(-90 60 56)"});
    svg(ring,"text",{x:60,y:61},value+(max===100?"%":" / "+max));el(cell,"b",name);
  }
}

const SHIP_COLORS={artisan:"#ae512f",crops:"#4d8c57",fish:"#3b7d8c",animal:"#d19a41",forage_mining:"#7b6796",other:"#8c8273"};

function renderShippingWidget(parent) {
  const sb=book.shipping_breakdown;
  if(!sb||!sb.total_shipped||!sb.categories||!sb.categories.length) return null;
  const wrap=el(parent,"div","","ship-grid");

  // Left: SVG Donut Chart + Category Legend
  const left=el(wrap,"article","","panel ship-donut-card");
  el(left,"h3",t("出货品类占比（按出货箱精确件数）","Shipped share by category (exact counts)"));
  const donutWrap=el(left,"div","","ship-donut-wrap");
  const donut=svg(donutWrap,"svg",{viewBox:"0 0 220 220",class:"ship-donut"});
  svg(donut,"circle",{cx:110,cy:110,r:74,fill:"none",stroke:"var(--rule)","stroke-width":26,opacity:.35});
  const segs=new Map();
  let offset=0;
  for(const cat of sb.categories) {
    const share=cat.count*100/sb.total_shipped;
    const color=SHIP_COLORS[cat.id]||SHIP_COLORS.other;
    const seg=svg(donut,"circle",{
      cx:110,cy:110,r:74,fill:"none",stroke:color,"stroke-width":26,
      pathLength:100,"stroke-dasharray":Math.max(.6,share)+" 100",
      "stroke-dashoffset":-offset,transform:"rotate(-90 110 110)",class:"ship-seg"
    });
    const cname=zh?(cat.label_zh||cat.label):(cat.label_en||cat.label);
    svg(seg,"title",{},cname+" · "+fmt(cat.count)+" ("+cat.pct+"%)");
    segs.set(cat.id,seg);
    offset+=share;
  }
  const centerNum=svg(donut,"text",{x:110,y:106,class:"ship-total"},fmt(sb.total_shipped));
  const centerSub=svg(donut,"text",{x:110,y:126,class:"ship-sub"},t("件 · "+sb.total_varieties+" 种","items · "+sb.total_varieties+" types"));
  const legend=el(donutWrap,"div","","ship-legend");
  function focusCat(cat) {
    segs.forEach((node,id)=>node.classList.toggle("dim",Boolean(cat&&id!==cat.id)));
    if(cat) {
      centerNum.textContent=cat.pct+"%";
      centerSub.textContent=(zh?(cat.label_zh||cat.label):(cat.label_en||cat.label))+" · "+fmt(cat.count);
    } else {
      centerNum.textContent=fmt(sb.total_shipped);
      centerSub.textContent=t("件 · "+sb.total_varieties+" 种","items · "+sb.total_varieties+" types");
    }
  }
  for(const cat of sb.categories) {
    const row=el(legend,"div","","ship-leg-row");
    const dot=el(row,"span","","ship-dot");
    dot.style.background=SHIP_COLORS[cat.id]||SHIP_COLORS.other;
    const cname=zh?(cat.label_zh||cat.label):(cat.label_en||cat.label);
    el(row,"b",cname);
    el(row,"span",fmt(cat.count)+t(" 件",""),"ship-leg-cnt");
    el(row,"strong",cat.pct+"%","ship-leg-pct");
    row.onmouseenter=()=>focusCat(cat);
    row.onmouseleave=()=>focusCat(null);
    const seg=segs.get(cat.id);
    if(seg) {
      seg.onmouseenter=()=>focusCat(cat);
      seg.onmouseleave=()=>focusCat(null);
    }
  }

  // Right: Top 8 Shipped Items Horizontal Bar Chart
  const right=el(wrap,"article","","panel ship-top-card");
  el(right,"h3",t("王牌出货单品 Top "+(sb.top_items||[]).length,"Top "+(sb.top_items||[]).length+" shipped items"));
  const bars=el(right,"div","","ship-bars");
  const top=sb.top_items||[];
  const maxQty=Math.max(1,...top.map(x=>x.count));
  top.forEach((item,idx)=>{
    const row=el(bars,"div","","ship-bar-row");
    const head=el(row,"div","","ship-bar-head");
    const leftMeta=el(head,"span","","ship-bar-name");
    el(leftMeta,"i","#"+(idx+1),"ship-rank");
    const dot=el(leftMeta,"span","","ship-dot");
    dot.style.background=SHIP_COLORS[item.category]||SHIP_COLORS.other;
    el(leftMeta,"b",zh?(item.name_zh||item.name):(item.name_en||item.name));
    el(leftMeta,"small",zh?(item.category_zh||""):(item.category_en||""),"ship-cat-pill");
    el(head,"span",fmt(item.count)+t(" 件","")+(" · "+item.pct+"%"),"ship-bar-val");
    const track=el(row,"div","","ship-track");
    const fill=el(track,"div","","ship-fill");
    fill.style.width=Math.max(2,item.count*100/maxQty)+"%";
    fill.style.background=SHIP_COLORS[item.category]||SHIP_COLORS.other;
  });
  return wrap;
}

function renderPersonaCard(parent, inStory=false) {
  const p=book.persona||{};
  const card=el(parent,"article","","persona-card reveal");
  el(card,"small",t("✦　星露谷年度农夫灵魂签　/　ANNUAL PERSONA　✦","✦　STARDEW VALLEY ANNUAL PERSONA　✦"));
  el(card,"div",p.archetype||m.world_name,"persona-title");
  if(p.tagline) el(card,"p",p.tagline,"persona-tag");
  tags(card,p.keywords||book.badges);
  el(card,"p",p.portrait||book.epilogue,"persona-portrait");
  el(card,"div",p.signature||m.protagonist,"persona-sign");
  if(inStory) {
    const acts=el(card,"div","","persona-actions");
    btn(acts,t("📖 查看长卷典藏与完整账本","📖 Open full book & ledger"),()=>{mode="book";render();},"primary");
    btn(acts,t("🖨 打印精装 PDF","🖨 Print / PDF"),printAsBook);
    btn(acts,t("↺ 重温第一页","↺ Replay from cover"),()=>goToSlide(0));
  }
}

/* ====== MODE 1: Immersive Annual Story Deck (QQ Music / Bilibili style) ====== */
function goToSlide(idx) {
  if(!slidesMeta.length) return;
  slideIndex=Math.max(0,Math.min(slidesMeta.length-1,idx));
  const stage=$(".story-stage");
  const ambient=$(".ambient-layer");
  const fill=$(".story-progress-fill");
  const dots=$(".story-dots");
  const labelNode=$(".story-controls span");
  const prevBtn=$("#story-prev");
  const nextBtn=$("#story-next");
  if(!stage) return;
  slidesMeta.forEach((meta,i)=>{
    meta.el.classList.toggle("is-active",i===slideIndex);
    meta.el.classList.toggle("is-past",i<slideIndex);
    meta.el.classList.toggle("is-future",i>slideIndex);
    if(i===slideIndex) meta.el.scrollTop=0;
    if(dots&&dots.children[i]) dots.children[i].classList.toggle("active",i===slideIndex);
  });
  const cur=slidesMeta[slideIndex];
  if(ambient) ambient.dataset.mood=document.body.dataset.theme==="midnight"?"night":cur.mood;
  if(fill) fill.style.width=((slideIndex+1)*100/slidesMeta.length)+"%";
  if(labelNode) labelNode.textContent=String(slideIndex+1).padStart(2,"0")+" / "+String(slidesMeta.length).padStart(2,"0")+" · "+cur.title;
  if(prevBtn) prevBtn.disabled=slideIndex===0;
  if(nextBtn) nextBtn.disabled=slideIndex===slidesMeta.length-1;
  if(cur.onEnter) cur.onEnter();
}

function renderStoryMode() {
  slidesMeta=[];
  const prog=el(main,"div","","story-progress");
  el(prog,"div","","story-progress-fill");
  const ambient=el(main,"div","","ambient-layer");
  ambient.dataset.mood="spring";
  for(let i=0;i<14;i++) {
    const pt=el(ambient,"span","","particle");
    pt.style.left=(4+((i*73)%92))+"%";
    pt.style.animationDuration=(9+(i%6)*2.4)+"s";
    pt.style.animationDelay=(-((i*1.7)%12))+"s";
    pt.style.setProperty("--dx",((i%2?1:-1)*(18+(i*7)%36))+"px");
  }
  const stage=el(main,"div","","story-stage");

  function addSlide(title, mood, extraCls="", onEnter=null) {
    const s=el(stage,"section","","slide story-scroll "+extraCls);
    s.dataset.mood=mood;
    const inner=el(s,"div","","slide-inner");
    slidesMeta.push({el:s,title,mood,onEnter});
    return inner;
  }

  // Slide 1: Cover Gate
  {
    const inner=addSlide(t("封面","Cover"),"spring","slide-cover");
    const box=el(inner,"article","","cover cover-box reveal");
    el(box,"small","❦　 "+m.game_name.toUpperCase()+"　 /　 "+m.game_version+"　 ❦");
    el(box,"h1",m.world_name);
    el(box,"h3",m.protagonist+"　·　"+m.current_date_label);
    valley(box);
    el(box,"p",book.preface,"lead");
    const cta=el(box,"div","","pulse-cue");
    btn(cta,t("✦ 翻开第一页 ↓","✦ Begin story ↓"),()=>goToSlide(1),"primary");
  }

  // Slide 2: Time & Hero Stats (QQ Music Hero Reveal)
  {
    const counters=[];
    const inner=addSlide(t("时光刻度","Time"),"summer","slide-stats",()=>{
      counters.forEach(([node,val,dec,suf])=>animateCounter(node,val,dec,suf));
    });
    const head=el(inner,"div","","hero-headline reveal");
    el(head,"small",t("✦　你的山谷时光刻度　✦","✦　YOUR TIME IN THE VALLEY　✦"));
    const big=el(head,"div","","hero-big");
    const hrNode=el(big,"b",String(m.hours_played));
    el(big,"span",t("小时","hours"));
    counters.push([hrNode,m.hours_played,m.hours_played%1?2:0,""]);
    el(head,"p",t("从第 1 年春 1 日到"+m.current_date_label+"，一共走过 "+(m.days_played||m.year*112)+" 个日夜。","From Year 1 Spring 1 to "+m.current_date_label+", across "+(m.days_played||m.year*112)+" days."));
    const grid=el(inner,"div","","hero-grid reveal");
    const stats=book.stats_summary||{};
    const cards=[
      [m.money_total,0," G",t("累计总收益","Lifetime earnings")],
      [stats.stepsTaken||m.days_played||0,0,stats.stepsTaken?t(" 步"," steps"):t(" 天"," days"),stats.stepsTaken?t("在山谷留下的足迹","Steps taken"):t("累计游玩天数","Days played")],
      [f.animal_count||f.building_count,0,f.animal_count?t(" 只伙伴"," animals"):t(" 座建筑"," buildings"),f.building_count+t(" 座农场建筑 · "," buildings · ")+book.relationships.length+t(" 位结识村民"," villagers")],
    ];
    for(const [val,dec,suf,sub] of cards) {
      const c=el(grid,"div","","hero-card");
      const b=el(c,"b",fmt(val)+suf);
      counters.push([b,val,dec,suf]);
      el(c,"small",sub);
    }
    const badgeWrap=el(inner,"div","","reveal");
    tags(badgeWrap,book.badges);
    if(book.snapshots.length>=2) {
      const wrap=el(inner,"div","","reveal");
      renderGrowthChart(wrap,true);
    }
  }

  // Slides 3..N: One Dedicated Slide per Year!
  const yearMoods=["spring","autumn","winter","summer"];
  for(const c of book.chapters) {
    const mood=yearMoods[(c.index-1)%yearMoods.length];
    const inner=addSlide(c.era_label,mood,"slide-year");
    const lay=el(inner,"div","","year-layout");
    const left=el(lay,"div","","year-left reveal");
    el(left,"div",String(c.index).padStart(2,"0"),"year-mark");
    el(left,"small","✦　"+c.era_label+"　/　"+c.subtitle);
    el(left,"h2",c.title);
    el(left,"p",c.prose,"year-prose");
    if(c.screenshots&&c.screenshots.length) {
      const photos=el(left,"div","","year-photos");
      for(const pic of c.screenshots) {
        const b=btn(photos,"",()=>openPhoto(pic));
        const img=el(b,"img");
        img.src=pic.rel_path;img.alt=pic.caption||pic.filename;img.loading="lazy";
        el(b,"span",(pic.date_label?pic.date_label+" · ":"")+(pic.caption||pic.filename));
      }
    }
    const right=el(lay,"div","","story-timeline story-scroll reveal");
    renderEventList(right,c.events);
  }

  // Slide Farm: Interactive SVG Farm Atlas
  {
    const inner=addSlide(t("农场航拍","Farm"),"summer","story-farm");
    const hd=el(inner,"div","","reveal");
    el(hd,"small",t("✦　农场俯瞰画卷　·　点击建筑查看动物花名册","✦　FARM ATLAS　·　SELECT ANY BUILDING TO INSPECT"));
    el(hd,"h2",m.world_name+" · "+farm.farm_type_label);
    const body=el(inner,"div","","reveal");
    renderFarmWidget(body,false);
  }

  // Slide Kinship: Midnight Starry Constellation
  {
    const inner=addSlide(t("星夜羁绊","Kinship"),"night","story-sky");
    const hd=el(inner,"div","","reveal");
    const topFriend=book.relationships[0];
    el(hd,"small",t("✦　鹈鹕镇羁绊星图　·　共结识 "+book.relationships.length+" 位村民","✦　CONSTELLATIONS OF KINSHIP　·　"+book.relationships.length+" VILLAGERS"));
    el(hd,"h2",topFriend?t("最亲近的名字，是"+topFriend.display_name,"Closest in town: "+topFriend.display_name):t("鹈鹕镇羁绊星图","Constellations of kinship"));
    const body=el(inner,"div","","reveal");
    renderSkyWidget(body,false);
  }

  // Slide Craft & Companions
  {
    const inner=addSlide(t("生灵与匠心","Craft"),"winter","slide-craft");
    const hd=el(inner,"div","","reveal");
    el(hd,"small",t("✦　五项全能与农场生灵录","✦　SKILLS, COMMUNITY & COMPANIONS"));
    el(hd,"h2",t("日复一日的耕耘与陪伴","Daily craft & living company"));
    const top=el(inner,"div","","craft-top reveal");
    const leftCol=el(top,"div");
    const skills=el(leftCol,"div","","craft-skills");
    for(const a of book.skills) {
      const cell=el(skills,"div","","panel");
      el(cell,"b",a.name+" "+a.level+(a.mastered?" ✦":""));
      meter(cell,a.level,a.max_level);
      el(cell,"small",a.professions.join(" · ")||a.xp+" XP");
    }
    const cc=book.community_center||{};
    const ccWrap=el(leftCol,"div");
    ccWrap.style.marginTop="12px";
    tags(ccWrap,f.route==="joja"?cc.joja:Object.entries(cc.rooms||{}).map(([k,v],i)=>(v?"✓ ":"○ ")+(zh?["锅炉房","工艺室","茶水间","鱼缸","布告栏","金库"][i]:k.slice(2))));
    renderRings(top,"craft-rings");
    const fam=el(inner,"div","","reveal");
    const petsAndKids=[...book.pets,...book.children].map(a=>"★ "+a.name+" · "+(zh?({Cat:"猫",Dog:"狗",Turtle:"龟",Child:"孩子"})[a.species]||a.species:a.species));
    const chips=el(fam,"div","","mini-chips story-scroll");
    petsAndKids.forEach(s=>el(chips,"span",s));
    for(const a of book.animals) el(chips,"span",a.name+" · "+a.display_species+" "+a.hearts.toFixed(1)+"♥");
  }

  // Slide Shipping Breakdown (100% Factual Shipped Donut + Top 8 Items)
  if(book.shipping_breakdown&&book.shipping_breakdown.total_shipped>0) {
    const sb=book.shipping_breakdown;
    const lead=sb.categories[0];
    const leadName=lead?(zh?(lead.label_zh||lead.label):(lead.label_en||lead.label)):"";
    const inner=addSlide(t("出货账本","Shipping"),"autumn","slide-shipping");
    const hd=el(inner,"div","","reveal");
    el(hd,"small",t("✦　出货箱 100% 精确统计　·　共 "+fmt(sb.total_shipped)+" 件 / "+sb.total_varieties+" 种物品","✦　EXACT SHIPPING BIN LEDGER　·　"+fmt(sb.total_shipped)+" ITEMS / "+sb.total_varieties+" VARIETIES"));
    el(hd,"h2",lead?t("支柱出货品类："+leadName+"（占 "+lead.pct+"%）","Top category: "+leadName+" ("+lead.pct+"%)"):t("农场出货结构账本","Farm shipping ledger"));
    const body=el(inner,"div","","reveal");
    renderShippingWidget(body);
  }

  // Final Slide: Collectible Annual Persona Poster Card
  {
    const inner=addSlide(t("年度农夫签","Persona"),"autumn","slide-persona");
    renderPersonaCard(inner,true);
  }

  // Right-side Dots & Bottom Navigation Pill
  const dots=el(main,"div","","story-dots");
  slidesMeta.forEach((meta,i)=>{
    const d=btn(dots,"",()=>goToSlide(i));
    d.title=meta.title;
    d.setAttribute("aria-label",meta.title);
  });
  const ctrls=el(main,"div","","story-controls");
  const prev=btn(ctrls,t("← 上一页","← Prev"),()=>goToSlide(slideIndex-1));
  prev.id="story-prev";
  el(ctrls,"span","");
  const next=btn(ctrls,t("下一页 →","Next →"),()=>goToSlide(slideIndex+1));
  next.id="story-next";

  if(slideIndex>=slidesMeta.length) slideIndex=0;
  goToSlide(slideIndex);
}

/* ====== MODE 2: Collectible Full-Scroll Book Mode (Print-Ready) ====== */
function renderBookMode() {
  const s=el(main,"article","","cover");
  el(s,"small","❦　 "+m.game_name.toUpperCase()+"　 /　 VOL. 01　 ❦");
  el(s,"h1",m.world_name);
  el(s,"h3",m.protagonist+"　·　"+m.current_date_label);
  valley(s);
  const metrics=el(s,"div","","metrics");
  for(const [value,name] of [[m.hours_played+" h",t("游玩时光","Time played")],[fmt(m.money_total)+" G",t("累计收益","Lifetime earnings")],[book.chapters.length+t(" 卷"," ch"),t("编年篇章","Chapters")]]) {
    const cell=el(metrics,"div");
    el(cell,"b",value);el(cell,"small",name);
  }
  tags(s,book.badges);
  el(s,"p",book.preface,"prose");

  const hist=section("history",t("鹈鹕镇编年史","The Pelican Town annals"),"I",t("编年","Annals"));
  renderGrowthChart(hist,false);
  for(const c of book.chapters) {
    const a=el(hist,"article","","chapter");
    el(a,"small",c.era_label);
    el(a,"h3",c.title);
    el(a,"p",c.prose,"prose");
    const row=el(a,"div","","columns");
    renderEventList(row,c.events);
    const gallery=el(row,"div","","gallery");
    for(const pic of c.screenshots) {
      const frame=btn(gallery,"",()=>openPhoto(pic));
      const img=el(frame,"img");
      img.src=pic.rel_path;img.alt=pic.caption||pic.filename;img.loading="lazy";
      el(frame,"span",pic.date_label+"　"+pic.caption);
    }
  }

  const fp=section("farm",t("农场航拍图","Farm atlas"),"II",t("农场","Farm"));
  el(fp,"p",farm.farm_type_label+"　 ·　"+farm.width+" × "+farm.height+"　 ·　"+t("按存档坐标绘制，草地与水岸为示意。","Recorded coordinates with decorative grass and shoreline."));
  renderFarmWidget(fp,true);

  const pp=section("friends",t("羁绊星图","Constellations of kinship"),"III",t("羁绊","Kinship"));
  renderSkyWidget(pp,true);

  const lp=section("ledger",t("生灵录与匠心账本","Field notes & craft"),"IV",t("账本","Ledger"));
  const grid=el(lp,"div","","grid");
  for(const a of book.skills) {
    const cell=el(grid,"div","","panel");
    el(cell,"b",a.name+"　"+a.level+(a.mastered?" ✦ Mastery":""));
    meter(cell,a.level,a.max_level);el(cell,"small",a.xp+" XP");
    el(cell,"p",a.professions.join(" · "));
  }
  const cc=book.community_center;
  el(lp,"h3",f.route==="joja"?t("Joja 发展账单","Joja development"):t("社区中心","Community Center"));
  tags(lp,f.route==="joja"?cc.joja:Object.entries(cc.rooms||{}).map(([k,v],i)=>(v?"✓ ":"○ ")+(zh?["锅炉房","工艺室","茶水间","鱼缸","布告栏","金库"][i]:k.slice(2))));
  renderRings(lp,"grid");
  if(book.shipping_breakdown&&book.shipping_breakdown.total_shipped>0) {
    el(lp,"h3",t("出货品类占比与王牌单品 Top 8","Shipped category share & Top 8 items"));
    renderShippingWidget(lp);
  }
  el(lp,"h3",t("家人与牧场名册","Household & herd"));
  tags(lp,[...book.pets,...book.children].map(a=>a.name+" · "+(zh?({Cat:"猫",Dog:"狗",Turtle:"龟",Child:"孩子"})[a.species]||a.species:a.species)+(a.species==="Child"?t(" · 成长阶段 "," · Stage ")+a.age:"")));
  const animals=el(lp,"div","","grid");
  for(const a of book.animals) {
    const cell=el(animals,"div","","panel");
    el(cell,"b",a.name+" · "+a.display_species);
    el(cell,"p",a.age_days+t(" 天"," days")+"　"+a.hearts.toFixed(1)+" ♥");
    el(cell,"small",a.home);
  }

  const end=section("end",t("尾声与存档考据","Afterword & sources"),"V",t("尾声","Colophon"));
  if(book.persona&&book.persona.archetype) renderPersonaCard(end,false);
  el(end,"p",book.epilogue,"prose");
  el(end,"small",m.game_name+" "+m.game_version+" · "+m.save_name);
  const table=el(end,"table");
  const stats=book.stats_summary||{},col=book.collection_summary||{};
  const showVal=v=>typeof v==="number"?fmt(v):Array.isArray(v)?v.join(", "):v;
  const curated=[
    [t("现有金币","Current gold"),fmt(m.money_current)+" G"],
    [t("累计收入","Lifetime earnings"),fmt(m.money_total)+" G"],
    [t("游玩天数","Days played"),stats.daysPlayed],
    [t("累计步数","Steps taken"),stats.stepsTaken],
    [t("播种数","Seeds sown"),stats.seedsSown],
    [t("作物出货","Crops shipped"),stats.cropsShipped],
    [t("物品出货","Items shipped"),stats.itemsShipped],
    [t("出货种类","Shipped varieties"),col.basicShipped],
    [t("钓鱼种类","Fish species caught"),col.fishCaught],
    [t("累计钓鱼","Total fish caught"),stats.fishCaught],
    [t("博物馆相关发现","Museum discoveries"),col.museum],
    [t("古物发现","Artifacts found"),col.archaeologyFound],
    [t("矿物发现","Minerals found"),col.mineralsFound],
    [t("烹饪配方","Cooking recipes"),col.cookingRecipes],
    [t("制作配方","Crafting recipes"),col.craftingRecipes],
    [t("成就数","Achievements"),col.achievements],
    [t("饮品产量","Beverages made"),stats.beveragesMade],
    [t("奶酪产量","Cheese made"),stats.cheeseMade],
    [t("腌制数量","Preserves made"),stats.preservesMade],
    [t("松露","Truffles found"),stats.trufflesFound],
    [t("击败怪物","Monsters slain"),stats.monstersKilled],
    [t("最深矿层","Deepest mine level"),stats.deepestMine],
    [t("头骨山洞层数","Skull Cavern depth"),stats.skullCavern],
    [t("金色核桃","Golden walnuts"),stats.goldenWalnutsFound],
    [t("钻石","Diamonds found"),stats.diamondsFound],
    [t("五彩碎片","Prismatic shards"),stats.prismaticShardsFound],
    [t("完成委托","Quests completed"),stats.questsCompleted],
    [t("烹饪份数","Items cooked"),stats.itemsCooked],
    [t("制作数量","Items crafted"),stats.itemsCrafted],
    [t("昏倒次数","Times passed out"),stats.timesUnconscious],
    [t("最爱之物","Favorite thing"),stats.favoriteThing],
    [t("宠物偏好","Pet"),stats.petType],
  ];
  const used=new Set(["daysPlayed","stepsTaken","seedsSown","cropsShipped","itemsShipped","fishCaught","beveragesMade","cheeseMade","preservesMade","trufflesFound","monstersKilled","deepestMine","skullCavern","goldenWalnutsFound","diamondsFound","prismaticShardsFound","questsCompleted","itemsCooked","itemsCrafted","timesUnconscious","favoriteThing","petType"]);
  for(const [labelText,val] of curated) {
    if(val===undefined||val===null||val==="") continue;
    const tr=el(table,"tr");el(tr,"th",labelText);el(tr,"td",showVal(val));
  }
  const extra=Object.entries(stats).filter(([k,v])=>!used.has(k)&&v!==0&&v!==""&&v!==null&&v!==undefined);
  if(extra.length) {
    const det=el(end,"details","","extra-stats");
    el(det,"summary",t("展开其余原始统计项（"+extra.length+" 项）","Show "+extra.length+" additional raw stats"));
    const t2=el(det,"table");
    for(const [k,v] of extra) {const tr=el(t2,"tr");el(tr,"th",k);el(tr,"td",showVal(v));}
  }
  btn(end,t("打印 / 导出 PDF","Print / PDF"),()=>window.print());
}

function render() {
  main.replaceChildren();$("nav").replaceChildren();$("#tools").replaceChildren();
  document.documentElement.lang=zh?"zh":"en";
  document.body.dataset.mode=mode;
  const tools=$("#tools");
  btn(tools,mode==="story"?t("📖 长卷典藏","📖 Book view"):t("✦ 沉浸翻页","✦ Story deck"),()=>{
    mode=mode==="story"?"book":"story";
    render();
    if(mode==="book") window.scrollTo(0,0);
  },mode==="story"?"active":"");
  btn(tools,document.body.dataset.theme==="midnight"?t("☀ 羊皮","☀ Paper"):t("☾ 星夜","☾ Night"),()=>{
    document.body.dataset.theme=document.body.dataset.theme==="midnight"?"parchment":"midnight";
    render();
  });
  btn(tools,t("EN","中文"),()=>{zh=!zh;render();});
  if(mode==="story") renderStoryMode();
  else renderBookMode();
}

/* ====== Wheel, Keyboard & Touch Flip Controls (Story Mode) ====== */
function canInnerScroll(target, deltaY) {
  let node=target;
  while(node&&node!==document.body) {
    if(node.classList&&node.classList.contains("story-scroll")&&node.scrollHeight>node.clientHeight+4) {
      if(deltaY>0&&node.scrollTop+node.clientHeight<node.scrollHeight-4) return true;
      if(deltaY<0&&node.scrollTop>4) return true;
    }
    node=node.parentElement;
  }
  return false;
}
window.addEventListener("wheel",e=>{
  if(mode!=="story"||$("dialog").open||Math.abs(e.deltaY)<18) return;
  if(canInnerScroll(e.target,e.deltaY)) return;
  e.preventDefault();
  const now=Date.now();
  if(now-wheelLock<460) return;
  wheelLock=now;
  goToSlide(slideIndex+(e.deltaY>0?1:-1));
},{passive:false});
window.addEventListener("keydown",e=>{
  if(mode!=="story"||$("dialog").open) return;
  if(e.target&&["INPUT","TEXTAREA","SELECT"].includes(e.target.tagName)) return;
  if(e.key==="ArrowDown"||e.key==="ArrowRight"||e.key==="PageDown"||(e.key===" "&&e.target===document.body)) {
    e.preventDefault();goToSlide(slideIndex+1);
  } else if(e.key==="ArrowUp"||e.key==="ArrowLeft"||e.key==="PageUp") {
    e.preventDefault();goToSlide(slideIndex-1);
  } else if(e.key==="Home") {
    e.preventDefault();goToSlide(0);
  } else if(e.key==="End") {
    e.preventDefault();goToSlide(slidesMeta.length-1);
  }
});
window.addEventListener("touchstart",e=>{
  if(mode!=="story"||!e.touches.length) return;
  touchY=e.touches[0].clientY;
},{passive:true});
window.addEventListener("touchend",e=>{
  if(mode!=="story"||touchY===null||!e.changedTouches.length) return;
  const dy=touchY-e.changedTouches[0].clientY;
  touchY=null;
  if(Math.abs(dy)<48||canInnerScroll(e.target,dy)) return;
  goToSlide(slideIndex+(dy>0?1:-1));
},{passive:true});
window.addEventListener("beforeprint",()=>{
  if(mode==="story") {mode="book";render();}
});
$("dialog").onclick=()=>$("dialog").close();
render();
