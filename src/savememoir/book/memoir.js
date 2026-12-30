"use strict";
const book = JSON.parse(document.querySelector("#data").textContent);
const {meta:m, fact_ledger:f, farm_map:farm} = book;
let zh = m.language === "zh";
const t = (cn,en) => zh ? cn : en;
const $ = sel => document.querySelector(sel);
const fmt = n => n.toLocaleString("en-US");
const main = $("main");
document.title = m.world_name + " · SaveMemoir";
document.body.dataset.theme = book.theme;

function el(parent, tag, text="", cls="") {
  const n=document.createElement(tag);
  if(cls) n.className=cls;
  if(text!=="") n.textContent=text;
  parent.append(n);
  return n;
}
function btn(parent,label,click,active=false) {
  const b=el(parent,"button",label,active?"active":"");
  b.onclick=click;
  return b;
}
function svg(p,tag,attrs={},text="") {
  const n=document.createElementNS("http://www.w3.org/2000/svg",tag);
  Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,v));
  if(text) n.textContent=text;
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

// An original linocut frontispiece, built from layered ridges and furrows.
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
function cover() {
  const s=el(main,"article","","cover");
  el(s,"small","❦　 "+m.game_name.toUpperCase()+"　 /　 VOL. 01　 ❦");
  el(s,"h1",m.world_name);
  el(s,"h3",m.protagonist+"　·　"+m.current_date_label);
  valley(s);
  const metrics=el(s,"div","","metrics");
  for(const [value,name] of [[m.hours_played+" h",t("游玩时光","Time played")],[fmt(m.money_total)+" G",t("累计收益","Lifetime earnings")],[m.snapshot_count,t("存档快照","Snapshots")]]) {
    const cell=el(metrics,"div");
    el(cell,"b",value);el(cell,"small",name);
  }
  tags(s,book.badges);
  el(s,"p",book.preface,"prose");
}
function chart(s) {
  const points=book.snapshots;
  if(points.length<2) return;
  const panel=el(s,"article","","panel");
  el(panel,"h3",t("岁月的刻度","Seasons of growth"));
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
}
function chronicle() {
  const s=section("history",t("鹈鹕镇编年史","The Pelican Town annals"),"I",t("编年","Annals"));
  chart(s);
  for(const c of book.chapters) {
    const a=el(s,"article","","chapter");
    el(a,"small",c.era_label);
    el(a,"h3",c.title);
    el(a,"p",c.prose,"prose");
    const row=el(a,"div","","columns");
    const list=el(row,"div","","events");
    for(const e of c.events) {
      const item=el(list,"div");
      el(item,"small",e.date_label);
      el(item,"b",e.title);
      if(e.summary) el(item,"span",e.category==="snapshot"?[e.facts.earnings,e.facts.buildings+t(" 座建筑"," buildings"),e.facts.animals+t(" 只动物"," animals")].join(" · "):e.summary);
    }
    const gallery=el(row,"div","","gallery");
    for(const pic of c.screenshots) {
      const open=()=>{
        $("dialog img").src=pic.rel_path;
        $("dialog p").textContent=pic.caption;
        $("dialog").showModal();
      };
      const frame=btn(gallery,"",open);
      const img=el(frame,"img");
      img.src=pic.rel_path;img.alt=pic.caption||pic.filename;img.loading="lazy";
      el(frame,"span",pic.date_label+"　"+pic.caption);
    }
  }
}
function mapPage() {
  const s=section("farm",t("农场航拍图","Farm atlas"),"II",t("农场","Farm"));
  el(s,"p",farm.farm_type_label+"　 ·　"+farm.width+" × "+farm.height+"　 ·　"+t("按存档坐标绘制，草地与水岸为示意。","Recorded coordinates with decorative grass and shoreline."));
  const layers={building:"building",crop:"crop",hoedirt:"crop",tree:"tree",fruit_tree:"tree",grass:"tree",machine:"machine",chest:"machine",sprinkler:"machine",floor:"floor",clump:"floor"};
  const bar=choices(s,[[t("全部","All"),""],[t("建筑","Buildings"),"building"],[t("作物","Crops"),"crop"],[t("林木","Trees"),"tree"],[t("加工","Machines"),"machine"],[t("步道","Paths"),"floor"]],key=>{
    for(const g of plot.querySelectorAll("[data-layer]")) g.style.display=!key||g.dataset.layer===key?"":"none";
  });
  let zoom=1;
  const scale=v=>{zoom=Math.min(5,Math.max(1,v));plot.style.width=zoom*100+"%";};
  btn(bar,"＋",()=>scale(zoom*1.5));btn(bar,"−",()=>scale(zoom/1.5));
  btn(bar,t("重置","Reset"),()=>scale(1));
  const row=el(s,"div","","split");
  const viewport=el(row,"div","","viewport");
  const {width:w,height:h,min_x:x0,min_y:y0}=farm;
  const plot=svg(viewport,"svg",{viewBox:[x0-1,y0-1,w+2,h+2].join(" "),class:"map"});
  const card=el(row,"aside");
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
  tags(s,Object.entries(farm.layer_counts).map(([k,v])=>(zh?({building:"建筑",crop:"作物",tree:"树木",fruit_tree:"果树",machine:"加工",sprinkler:"洒水器",chest:"箱子",floor:"步道",grass:"草地",hoedirt:"耕地",clump:"障碍物"})[k]||k:k)+" · "+v));
}
function people() {
  const s=section("friends",t("羁绊星图","Constellations of kinship"),"III",t("羁绊","Kinship"));
  const row=el(s,"div","","split");
  const plot=svg(row,"svg",{viewBox:"-360 -360 720 720",class:"sky"});
  const card=el(row,"aside");
  const groups=["spouse","inner","friend","acquaintance"];
  tags(s,zh?["Ⅰ 伴侣 / 室友","Ⅱ 挚友 ≥ 8 ♥","Ⅲ 好友 4–7 ♥","Ⅳ 相识 < 4 ♥"]:["Ⅰ Partners","Ⅱ Close ≥ 8 ♥","Ⅲ Friends 4–7 ♥","Ⅳ Acquaintances < 4 ♥"]);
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
  choices(s,[[t("全部","All"),0],[t("伴侣与挚友","Closest"),1],[t("可攻略角色","Romanceable"),2]],filter);
  const list=el(s,"div","","grid");
  function filter(key) {
    list.replaceChildren();
    all.filter(n=>!key||(key===1?groups.indexOf(n.tier)<2:n.romanceable)).forEach(n=>{
      const b=btn(list,n.display_name+"　"+n.hearts+" ♥",()=>{show(n);card.scrollIntoView({block:"center"});});
      meter(b,n.hearts,n.max_hearts);
    });
  }
  filter(0);
}
function ledger() {
  const s=section("ledger",t("生灵录与匠心账本","Field notes & craft"),"IV",t("账本","Ledger"));
  const grid=el(s,"div","","grid");
  for(const a of book.skills) {
    const cell=el(grid,"div","","panel");
    el(cell,"b",a.name+"　"+a.level+(a.mastered?" ✦ Mastery":""));
    meter(cell,a.level,a.max_level);el(cell,"small",a.xp+" XP");
    el(cell,"p",a.professions.join(" · "));
  }
  const cc=book.community_center;
  el(s,"h3",f.route==="joja"?t("Joja 发展账单","Joja development"):t("社区中心","Community Center"));
  tags(s,f.route==="joja"?cc.joja:Object.entries(cc.rooms||{}).map(([k,v],i)=>(v?"✓ ":"○ ")+(zh?["锅炉房","工艺室","茶水间","鱼缸","布告栏","金库"][i]:k.slice(2))));
  const rings=el(s,"div","","grid");
  for(const [name,value,max] of [[t("博物馆发现","Museum finds"),book.collection_summary.museum||0,95],[t("矿井","Mines"),Math.min(120,f.deepest_mine),120],[t("估算完美度","Estimated progress"),f.perfection_estimate,100]]) {
    const cell=el(rings,"div","","ring");
    const ring=svg(cell,"svg",{viewBox:"0 0 120 112"});
    for(const color of ["var(--rule)","var(--accent)"]) svg(ring,"circle",{cx:60,cy:56,r:44,fill:"none",stroke:color,"stroke-width":6,pathLength:100,"stroke-dasharray":color==="var(--rule)"?"100 0":Math.min(100,value*100/max)+" 100",transform:"rotate(-90 60 56)"});
    svg(ring,"text",{x:60,y:61},value+(max===100?"%":" / "+max));el(cell,"b",name);
  }
  el(s,"h3",t("家人与牧场名册","Household & herd"));
  tags(s,[...book.pets,...book.children].map(a=>a.name+" · "+(zh?({Cat:"猫",Dog:"狗",Turtle:"龟",Child:"孩子"})[a.species]||a.species:a.species)+(a.species==="Child"?t(" · 成长阶段 "," · Stage ")+a.age:"")));
  const animals=el(s,"div","","grid");
  for(const a of book.animals) {
    const cell=el(animals,"div","","panel");
    el(cell,"b",a.name+" · "+a.display_species);
    el(cell,"p",a.age_days+t(" 天"," days")+"　"+a.hearts.toFixed(1)+" ♥");
    el(cell,"small",a.home);
  }
  const end=section("end",t("尾声与存档考据","Afterword & sources"),"V",t("尾声","Colophon"));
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
  btn($("#tools"),document.body.dataset.theme==="midnight"?t("☀ 羊皮","☀ Paper"):t("☾ 星夜","☾ Night"),()=>{
    document.body.dataset.theme=document.body.dataset.theme==="midnight"?"parchment":"midnight";
    render();
  });
  btn($("#tools"),t("EN","中文"),()=>{zh=!zh;render();});
  cover();chronicle();mapPage();people();ledger();
}
$("dialog").onclick=()=>$("dialog").close();
render();
