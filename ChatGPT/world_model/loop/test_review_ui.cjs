/* Exercise production rendering and polling without a browser dependency or real verdicts. */
const {test}=require("node:test"), assert=require("node:assert/strict");
const vm=require("node:vm"), fs=require("node:fs"), path=require("node:path");
class Element {
  constructor(){this.dataset={};this.children=[];this.textContent="";this.hidden=false}
  append(...children){this.children.push(...children)}
  replaceChildren(...children){this.children=children}
  setAttribute(){}
  querySelectorAll(){return []}
  showModal(){this.open=true}
  getContext(){return {createImageData:n=>({data:new Uint8ClampedArray(n*n*4)}),putImageData(){},
    clearRect(){},drawImage(){},beginPath(){},arc(){},stroke(){}}}
  text(){return [this.textContent,...this.children.map(c=>c.text())].join(" ")}
}
test("a changed polling response updates an expanded ticket without resetting its draft",async()=>{
  const ids=new Map(), get=id=>{if(!ids.has(id))ids.set(id,new Element());return ids.get(id)};
  const ticket={id:"C-002",state:"plate",name:"Replay fixture",percent:100,description:"A test"};
  const stats={status:"queued",tokens:null}, replay={summary:{status:"In progress"},controls:{},
    tickets:{"C-002":{disposition:"pending",agents:{verify:{...stats},visual:{...stats},goal:{...stats}}}}};
  const api={candidates:[ticket],summary:{awaiting_author:[]},stops:[],history:[],replay};
  api.trial={summary:{status:"Running"},controls:{},tickets:{"C-001":{disposition:"pending",
    agents:{verify:{...stats},visual:{...stats},goal:{...stats}}}}};
  api.attribution=JSON.parse(JSON.stringify(api.trial));
  let tick;
  const context={document:{createElement:()=>new Element(),getElementById:get},
    fetch:async()=>({ok:true,json:async()=>JSON.parse(JSON.stringify(api))}),setInterval:fn=>{tick=fn}};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,"review.js"),"utf8"),context);
  await new Promise(resolve=>setImmediate(resolve));
  assert.match(get("cards").text(),/Open reviewer activity/);
  get("cards").children[0].onclick();
  assert.equal(get("detail").open,true);
  assert.match(get("replayDetail").text(),/Tokens unmeasured/);
  get("note").value="Keep my draft";
  Object.assign(replay.tickets["C-002"].agents.verify,{status:"checked",note:"Values agree",tokens:0});
  replay.controls.identical={status:"pass",note:"No visible change"};
  const pair=get("trialPairs").children[0];
  pair.open=true;
  api.trial.tickets["C-001"].disposition="progress";
  api.trial.tickets["C-001"].agents.goal.note="Branch and bench checks passed";
  const attributionPair=get("attributionPairs").children[0];
  attributionPair.open=true;
  const attribution=api.attribution.tickets["C-001"];
  attribution.agents.goal.note="Held";
  attribution.agents.verify.note="Candidate bench 50 m";
  attribution.disposition="Revise · bench loss";
  api.liveReviews={"C-002":{status:"Verification veto",note:"Diagnostic review",
    agents:{verify:{...stats},visual:{...stats,note:"Eyes preferred B"},goal:{...stats}},
    plates:{main:{url:"/review-plate/test",mapping:"B = parent",decision:"B preferred"}}}};
  await tick();
  assert.match(get("liveReviewDetail").text(),/Eyes preferred B/);
  assert.match(get("latestPlates").text(),/Open blind comparison at full size.*B preferred/);
  api.candidates.unshift({...ticket,id:"C-009",state:"open",description:"Target wall variation"});
  api.liveReviews["C-009"]={status:"Reviewing",plates:{},agents:{verify:{...stats},visual:{...stats},goal:{...stats}}};
  await tick();
  assert.match(get("latestPlates").text(),/C-002.*Blind comparison/i);
  assert.match(get("currentWork").text(),/C-009 · Reviewing.*Target wall variation/);
  api.liveReviews["C-009"].handoff={summary:"Three attempts",stalled:"Bench loss",decision:"Choose reach"};
  api.liveReviews["C-009"].plates.comparison={url:"/review-plate/diagnostic"};
  await tick();
  assert.match(get("currentWork").text(),/Three attempts.*Bench loss.*Choose reach/);
  const diagFigure=get("currentWork").children.find(el=>el.children[0]?.href==="/review-plate/diagnostic");
  assert.equal(diagFigure.children[0].children[0].src,"/review-plate/diagnostic");
  assert.match(diagFigure.text(),/C-009 diagnostic · numerical review only.*Choose reach/);
  assert.match(get("latestPlates").text(),/C-002.*Blind comparison/i);
  api.candidates[0].state="failed";
  api.liveReviews["C-009"].handoff.resolution="Use the earlier reach.";
  await tick();
  assert.equal(get("currentWork").hidden,true);
  assert.match(get("liveReviewDetail").text(),/Open blind comparison at full size.*B preferred.*B = parent/);
  assert.equal(get("attributionPairs").children[0],attributionPair);
  assert.equal(attributionPair.open,true);
  assert.match(attributionPair.text(),/Validated goal · Revise · bench loss/);
  assert.match(attributionPair.text(),/Measured protections.*Candidate bench 50 m/);
  assert.match(attributionPair.text(),/Raw goal reviewer response.*Held/);
  assert.equal(get("trialPairs").children[0],pair);
  assert.equal(pair.open,true);
  assert.match(pair.text(),/Pair 1 · progress/);
  assert.match(pair.text(),/Branch and bench checks passed/);
  assert.doesNotMatch(pair.text(),/C-001/);
  assert.equal(get("note").value,"Keep my draft");
  assert.equal(get("detail").open,true);
  assert.match(get("replayDetail").text(),/Values agree/);
  assert.match(get("replayDetail").text(),/0 tokens/);
  assert.match(get("replayOverview").text(),/Identical pair control · pass/);
});
