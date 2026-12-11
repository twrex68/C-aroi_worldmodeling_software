"use strict";
const $=id=>document.getElementById(id);
const make=(tag,txt,cls)=>{const el=document.createElement(tag);if(txt!=null)el.textContent=txt;if(cls)el.className=cls;return el};
let state,selected,archive=false,saving=false,last="",requesting=false;
const cache=new Map();
function planet(canvas,key,percent){
  const n=canvas.width, ctx=canvas.getContext("2d"), k=key+"@"+n;
  if(!cache.has(k)){
    let seed=2166136261;for(const c of key)seed=Math.imul(seed^c.charCodeAt(0),16777619)>>>0;
    const rand=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
    const phase=Array.from({length:9},()=>rand()*6.283), hue=rand();
    const land=hue>.55?[216,174,116]:[149,196,153], ocean=hue>.55?[64,111,136]:[49,120,140];
    const img=ctx.createImageData(n,n);
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){
      const x=(i+.5-n/2)/(n*.44),y=(j+.5-n/2)/(n*.44),r=x*x+y*y;if(r>=1)continue;
      const z=Math.sqrt(1-r),u=Math.atan2(x,z),v=Math.asin(y);
      const h=Math.sin(u*4+phase[0]+Math.sin(v*5+phase[1]))+.8*Math.cos(v*6+phase[2]+Math.sin(u*6))+.36*Math.sin(u*13+v*15+phase[3])+.17*Math.cos(u*32-v*21+phase[4])+.09*Math.sin(u*61+v*65);
      const shade=.29+.78*Math.max(0,-x*.57-y*.42+z*.64),ice=Math.abs(v)>1.14+.09*Math.sin(u*5);
      const color=ice?[211,223,211]:h>.1?land:h>-.06?[154,182,154]:ocean;
      const idx=(j*n+i)*4,relief=1+.08*Math.sin(h*8)+.045*Math.sin(u*29+v*44);
      for(let b=0;b<3;b++)img.data[idx+b]=color[b]*shade*relief+(1-z)**4*41;
      img.data[idx+3]=255;
    }
    const disk=document.createElement("canvas");disk.width=disk.height=n;disk.getContext("2d").putImageData(img,0,0);cache.set(k,disk);
  }
  ctx.clearRect(0,0,n,n);ctx.globalAlpha=percent/100;ctx.drawImage(cache.get(k),0,0);ctx.globalAlpha=1;
  ctx.strokeStyle="#779f966e";ctx.lineWidth=n/160;ctx.beginPath();ctx.arc(n/2,n/2,n*.44,0,7);ctx.stroke();
}
planet($("heroPlanet"),"Cëaroi terrain",100);
function time(s){if(!s)return "Not recorded";const d=new Date(s.replace(" ","T"));return isNaN(d)?s:d.toLocaleString(undefined,{month:"short",day:"numeric",year:"numeric",hour:"numeric",minute:"2-digit"})}
function status(r){if(r.goal)return ({revise:"Sent back",pass:"Pass",reject:"Rejected",unsure:"Unsure"})[r.goal.disposition];if(r.visual)return "In review";if(r.verify&&r.state==="plate")return "Verified";return r.author?({accept:"Approved for progress",better:"Needs work · better",same:"Needs work · same",worse:"Needs work · worse"}[r.author.verdict]):({plate:r.image?"Awaiting review":"Plate unavailable",open:"In progress",failed:"Failed",pass:"Passed",fail:"Failed",blocked:"Blocked",queued:"Queued"}[r.state]||r.state)}
function timing(r){return [r.start?"Started "+time(r.start):"Start not recorded",r.end?"Closed "+time(r.end):r.eta?(r.estimate+" · "+time(r.eta)):"ETA unavailable"]}
function setView(a){archive=a;last="";draw();(a?$("archive"):$("live")).focus()}
$("archive").onclick=()=>setView(true);$("live").onclick=()=>setView(false);
const roleLabels={verify:"Verification",visual:"Visual review",goal:"Goal review"};
function renderReplay(){
  const replay=state.replay, overview=$("replayOverview"), panel=$("replayDetail");
  overview.hidden=archive||!replay;
  if(!overview.hidden){
    const key=JSON.stringify([replay.summary,replay.controls]);
    if(key!==overview.dataset.key){
      overview.dataset.key=key;
      overview.replaceChildren(make("small","SHADOW REPLAY"),make("h3",replay.summary.status||"Reviewer calibration"));
      if(replay.summary.note)overview.append(make("p",replay.summary.note));
      for(const [id,control] of Object.entries(replay.controls))overview.append(make("p",(id==="identical"?"Identical pair":"Damaged terrain")+" control · "+[control.status||"Pending",control.note].filter(Boolean).join(" · ")));
    }
  }
  const ticket=replay?.tickets?.[selected?.id];
  panel.hidden=!ticket;
  if(!ticket)return;
  const key=JSON.stringify([selected.id,ticket]);
  if(key===panel.dataset.key)return;
  panel.dataset.key=key;
  panel.replaceChildren(make("small","BLIND REPLAY"),make("h3","Reviewer activity"),
    make("p","Replay disposition · "+(ticket.disposition||"Pending")));
  appendAgents(panel,ticket);
}
function appendAgents(panel,ticket,labels=roleLabels){
  for(const [role,label] of Object.entries(labels)){
    const a=ticket.agents[role],line=make("article",null,"agent");
    line.append(make("b",label),make("span",a.status||"Pending","badge"),
      make("p",a.note||"No finding recorded yet."),
      make("div",(a.tokens==null?"Tokens unmeasured":a.tokens+" tokens")+" · "+(a.updated?"Updated "+time(a.updated):"Update time unavailable"),"meta"));
    panel.append(line);
  }
}
function renderLiveReview(){
  const reviews=state.liveReviews||{};
  const latest=state.candidates.find(row=>reviews[row.id]?.plates?.main?.url);
  const current=state.candidates[0], review=reviews[current?.id], work=$("currentWork");
  const pending=current && !current.goal && (current.state==="open" || (current.verify && !current.author));
  const needsDecision=review?.handoff?.decision && !review.handoff.resolution;
  work.hidden=archive || !(pending || needsDecision);
  if(!work.hidden){
    const key=JSON.stringify([current,review,state.workingBaseline,state.visualAnchor]);
    if(work.dataset.key!==key){
      work.dataset.key=key;
      work.replaceChildren(make("h2",current.id+" · "+(review?.status||status(current))),make("p",current.description));
      if(current.change)work.append(make("p",current.change));
      if(state.workingBaseline && state.visualAnchor)work.append(make("p","Working baseline "+state.workingBaseline+" · Visual anchor "+state.visualAnchor,"meta"));
      if(review?.note)work.append(make("p",review.note));
      if(needsDecision){
        const comparison=review.plates?.comparison;
        if(comparison?.url && !review.plates?.main?.url){
          const figure=make("figure"), caption=make("figcaption");
          const title=current.id+" diagnostic · numerical review only";
          caption.append(make("h4",title));
          appendHandoff(caption,review.handoff);
          figure.append(plateLink(comparison,title,current.id),caption);
          work.append(figure);
        }else appendHandoff(work,review.handoff);
      }
      const open=make("button","Open "+current.id+" activity");
      open.onclick=()=>details(current);
      work.append(open);
    }
  }
  renderPlateGallery($("latestPlates"), archive?null:latest, reviews, true);
  renderPlateGallery($("liveReviewDetail"), selected, reviews, false);
}
function appendHandoff(section,handoff){
  section.append(make("h3",handoff.resolution?"Decision resolved":"Decision requested"));
  const labels={summary:"Work completed",stalled:"Where progress stopped",decision:handoff.resolution?"Question raised":"Your decision",recommendation:"Recommended next step",resolution:"Author decision"};
  for(const [key,label] of Object.entries(labels)){
    if(handoff[key])section.append(make("h4",label),make("p",handoff[key]));
  }
}
function plateLink(plate,title,id){
  const link=make("a"),img=make("img");
  link.href=plate.url;link.target="_blank";link.rel="noopener";
  img.alt=title+" for "+id;img.loading="eager";img.src=plate.url;
  img.onerror=()=>{img.hidden=true;link.append(make("p","Published image unavailable or changed."))};
  link.append(img,make("span","Open "+title.toLowerCase()+" at full size"));
  return link;
}
function renderPlateGallery(section,ticket,reviews,onBoard){
  const review=ticket && reviews[ticket.id];
  section.hidden=!review;
  if(!review)return;
  const key=JSON.stringify([ticket.id,review]);
  if(key===section.dataset.key)return;
  section.dataset.key=key;
  section.replaceChildren(make("h2",ticket.id+(review.plates.main?.url?" · Reviewed plates and decisions":" · Reviewer activity")));
  const names={main:"Blind comparison",identical:"Identical control",damaged:"Damaged control",comparison:"Same-age comparison",profile:"Rim-to-river profile"};
  for(const [name,title] of Object.entries(names)){
    const plate=review.plates[name];
    if(!plate)continue;
    const figure=make("figure"), caption=make("figcaption");
    caption.append(make("h4",title));
    if(plate.decision)caption.append(make("p",plate.decision));
    if(plate.mapping)caption.append(make("p",plate.mapping,"meta"));
    if(plate.note)caption.append(make("p",plate.note));
    
    if(plate.url){
      figure.append(plateLink(plate,title,ticket.id));
    }
    figure.append(caption);section.append(figure);
  }
  if(review.status)section.append(make("b",review.status));
  if(review.note)section.append(make("p",review.note));
  if(!onBoard && review.handoff?.decision)appendHandoff(section,review.handoff);
  appendAgents(section,review);
  if(onBoard){
    const open=make("button","Open "+ticket.id+" review");
    open.onclick=()=>details(ticket);
    section.append(open);
  }}

const trialRows = {trial:new Map(), attribution:new Map()};
const attributionLabels = {verify:"Measured protections", visual:"Blind visual review", goal:"Raw goal reviewer response"};
function renderTrial(feed){
  const trial=state[feed], section=$(feed+"Overview"), trialPairs=trialRows[feed];
  section.hidden=archive||!trial;
  if(section.hidden)return;
  const head=$(feed+"Summary");
  const statusText=[trial.summary.status,trial.summary.note].filter(Boolean).join(" · ");
  if(head.textContent!==statusText)head.textContent=statusText;
  for(const [id,row] of trialPairs){
    if(!Object.hasOwn(trial.tickets,id)){row.details.remove();trialPairs.delete(id)}
  }
  for(const [id,ticket] of Object.entries(trial.tickets).sort(([left],[right])=>left.localeCompare(right))){
    let row=trialPairs.get(id);
    if(!row){
      const details=make("details"), summary=make("summary"), body=make("div");
      details.append(summary,body);
      $(feed+"Pairs").append(details);
      row={details,summary,body,key:null};
      trialPairs.set(id,row);
    }
    const key=JSON.stringify(ticket);
    if(row.key===key)continue;
    row.key=key;
    row.summary.textContent="Pair "+Number(id.slice(2))+" · "+(feed==="attribution"?"Validated goal · ":"")+(ticket.disposition||"Pending");
    row.body.replaceChildren();
    appendAgents(row.body,ticket,feed==="attribution"?attributionLabels:roleLabels);
  }
}
function draw(){
  if(!state)return;renderLiveReview();renderReplay();renderTrial("attribution");renderTrial("trial");
  const rows=archive?state.history:state.candidates, sig=JSON.stringify([rows,state.stops,archive,state.candidates,state.summary,Object.keys(state.replay?.tickets||{})]);
  if(last===sig)return;last=sig;
  $("live").setAttribute("aria-pressed",String(!archive));$("archive").setAttribute("aria-pressed",String(archive));
  const cs=state.candidates;$("active").textContent=cs.filter(r=>r.state==="open").length;$("waiting").textContent=state.summary.awaiting_author.length;$("accepted").textContent=cs.filter(r=>r.author?.verdict==="accept").length;
  $("section").textContent=archive?"Ticket history":"Candidate work";$("count").textContent=rows.length+" "+(archive?"tickets":"candidates");
  $("notice").textContent=archive?"The ticket harness is retired. Its records are read-only.":[...state.summary.awaiting_author.map(id=>id+" needs your decision"),...state.stops.map(s=>"STOP · "+s)].join("  ");
  if(!archive){const s=state.summary,r=s.release;
    $("notice").append(make("div","Sent back "+s.revised+" · Rejected "+s.rejected+" · False reports "+s.false_reports+" · Review tokens this release "+(r?.review_tokens??0)+" / "+(r?.release?.review_tokens??"unset")+" · Reviewer agreement: "+s.agreement,"meta"));}
  const list=$("cards");list.replaceChildren();
  if(!rows.length){const box=make("section",null,"empty");box.append(make("h3","No candidates yet"),make("p","Released candidates will appear here when opened in the harness. Finished plates can be reviewed here."));const b=make("button","View ticket history");b.onclick=()=>setView(true);box.append(b);list.append(box)}
  for(const r of rows){const card=make("button",null,"card"),c=make("canvas");c.width=c.height=112;c.setAttribute("aria-hidden","true");planet(c,r.id,r.percent);const body=make("div");body.append(make("span",r.id+"  /  "+status(r),"badge"),make("h3",r.name),make("p",r.description));const meta=make("div",null,"meta");for(const v of [...timing(r),archive?null:"Round "+r.round,archive?null:r.percent+"% complete"].filter(Boolean))meta.append(make("span",v));if(state.replay?.tickets?.[r.id])meta.append(make("span","Open reviewer activity","badge"));body.append(meta);card.append(c,body);card.onclick=()=>details(r);list.append(card)}
}
function details(r){
  selected=r;renderLiveReview();renderReplay();$("title").textContent=r.name;$("itemid").textContent=r.id+"  /  "+status(r);const out=$("content");out.replaceChildren(make("p",r.description));
  if(r.change)out.append(make("p","Proposed change · "+r.change));
  for(const v of timing(r))out.append(make("div",v,"meta"));
  if(r.end&&r.eta)out.append(make("div",r.estimate+" · "+time(r.eta),"meta"));
  if(r.failure)out.append(make("p",r.failure));
  for(const [role,msg] of [["Verify",r.verify?.summary],["Visual",r.visual?.note],["Tiebreak",r.tiebreak?.note],["Goal",r.goal?.note],["Suggestion",r.goal?.suggest]])if(msg)out.append(make("p",role+" · "+msg));
  if(r.critic&&!r.visual)out.append(make("p","Critic · "+r.critic.verdict+" · "+r.critic.note));
  if(r.author)out.append(make("p","Author · "+r.author.verdict+" · "+(r.author.note||"No note")));
  $("decision").hidden=true;
  if(r.diagnostic){const link=make("a","Open partial comparison at full size");link.href="/diagnostic/"+r.id;link.target="_blank";link.rel="noopener";const img=make("img");img.src=link.href;img.alt="Saved checkpoint beside parent terrain; incomplete run";link.append(img);out.append(link)}
  if(r.image){const img=make("img");img.alt="Terrain plate for "+r.id;const link=make("a");link.href="/plate/"+r.id+"?v="+r.revision;link.target="_blank";link.rel="noopener";link.append(img,make("span","Open full-size plate"));out.append(link);img.onload=()=>{if(selected===r)$("decision").hidden=false};img.onerror=()=>{$("feedback").textContent="Plate unavailable. Reopen after the file is restored."};img.src=link.href}
  $("note").value="";$("reasons").hidden=true;$("feedback").textContent="";$("detail").showModal();
}
$("dismiss").onclick=()=>$("detail").close();$("detail").onclose=()=>{selected=null};
$("reject").onclick=()=>{$("reasons").hidden=false;$("reasons").querySelector("button").focus()};
$("approve").onclick=()=>judge("accept");for(const b of $("reasons").querySelectorAll("button"))b.onclick=()=>judge(b.dataset.v);
async function judge(verdict){
  if(saving||!selected)return;saving=true;
  try{const result=await fetch("/verdict",{method:"POST",headers:{"Content-Type":"application/json","X-Review-Key":state.token},body:JSON.stringify({id:selected.id,revision:selected.revision,verdict,note:$("note").value})});if(!result.ok)throw Error((await result.json()).error||"Unable to save. Reopen the artifact and try again.");$("decision").hidden=true;$("feedback").textContent="Verdict saved · "+(verdict==="accept"?"approved for progress":"disapproved ("+verdict+")");$("itemid").textContent=selected.id+" / Review saved";await refresh()}catch(e){$("feedback").textContent=e.message}finally{saving=false}
}
async function refresh(){if(requesting)return;requesting=true;try{const res=await fetch("/api");if(!res.ok)throw Error();state=await res.json();draw();$("connection").textContent="Connected"}catch{$("connection").textContent="Disconnected · retrying"}finally{requesting=false}}
refresh();setInterval(refresh,3500);
