"use strict";
const $=s=>document.querySelector(s);
const form=$("form"),statusLine=$("[role=status]");
let loaded=false,busy=false;
async function api(path,body) {
  const response=await fetch("/api/"+path,body===undefined?{}:{method:"POST",body});
  const data=await response.json();
  if(!response.ok) throw new Error(data.error);
  return data;
}
async function task(fn) {
  if(busy) return;
  busy=true;
  for(const b of form.querySelectorAll("button")) b.disabled=true;
  statusLine.textContent="正在整理书稿…";
  try {await fn();} catch(err){statusLine.textContent=err.message;}
  finally {
    busy=false;
    for(const b of form.querySelectorAll("button")) b.disabled=false;
    $("#generate").disabled=!loaded;
  }
}
function state(data) {
  const s=data.save;
  loaded=Boolean(s);
  $("#summary").textContent=s?[s.farmer,s.farm,s.date,s.animals+" 只动物",s.snapshots+" 份快照"].join(" · "):"";
  $("#count").textContent=data.screenshots.length+" 张截图 · 最多收录 48 张";
  $("#count").title=data.screenshots.join("\n");
  statusLine.textContent=loaded?"已载入 · 生成后更新预览":"等待装入存档";
}
function preview() {
  $("iframe").src="/preview/?edition="+Date.now();
  $("iframe").hidden=$("#full").hidden=$(".exports").hidden=false;
  $("#empty").hidden=true;
  statusLine.textContent="回忆录已生成";
}
async function generate() {
  const options=Object.fromEntries(new FormData(form));
  form.elements.ai_api_key.value="";
  if(!options.ai_provider) delete options.ai_api_key;
  const result=await api("generate",JSON.stringify(options));
  preview();
  if(result.warnings.length) statusLine.textContent=result.warnings.join(" · ");
}
form.onsubmit=e=>{e.preventDefault();task(generate);};
$("#demo").onclick=()=>task(async()=>{
  state(await api("load-demo","{}"));
  if(!form.elements.ai_provider.value) await generate();
});
$("#clear").onclick=()=>task(async()=>state(await api("clear-screenshots","{}")));
for(const zone of document.querySelectorAll(".drop")) {
  const input=zone.querySelector("input");
  const send=files=>task(async()=>{
    const save=zone.id==="save";
    for(const file of Array.from(files)) {
      state(await api("upload-"+(save?"save":"screenshot")+"?filename="+encodeURIComponent(file.name),file));
      if(save) break;
    }
    input.value="";
  });
  input.onchange=()=>send(input.files);
  zone.ondragover=e=>{e.preventDefault();zone.classList.add("over");};
  zone.ondragleave=()=>zone.classList.remove("over");
  zone.ondrop=e=>{e.preventDefault();zone.classList.remove("over");send(e.dataTransfer.files);};
}
task(async()=>{const data=await api("state");state(data);if(data.preview) preview();});
