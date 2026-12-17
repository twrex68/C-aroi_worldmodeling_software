$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$run=(Get-Content run.json -Raw|ConvertFrom-Json).verify
$v=Get-Content "$run/out/VERIFY.json" -Raw|ConvertFrom-Json
if($v.candidate -ne 'C-055'){throw 'Wrong candidate'}
$m=$v.measures
$profiles=Get-Content profile_r1/out/PROFILE.json -Raw|ConvertFrom-Json
function Format-PanelValues($entry){
    "'{0:F2}','{1:F2}','{2:F1}%','{3:F3}'" -f $entry.southeast.median_m,$entry.minor.southeast.mean_side_m,$entry.breaks.southeast.both_break_pct,$entry.southeast.fine_m[0]
}
$old=Get-Content ../breaks52/COMPARE.html -Raw
$head=$old.Split('<script>')[0].Replace('verify_r3',$run).Replace('C-052','C-053').Replace('Slope breaks','Continuous profiles').Replace('34.60 m','').Replace('4.48 m','')
$head=$head.Replace('<button id="network">','<button id="proposal">Before enforcement</button><button id="network">').Replace('<dt>Changed drainage links</dt><dd>0</dd>','<dt>Paired breaks sustained for at least 250 m</dt><dd id="runs"></dd><dt>Fine texture · median residual</dt><dd id="residual"></dd><dt>Changed dry links on the full panel</dt><dd id="links"></dd>').Replace('All three views use the same 64 km drainage network, river stages and lighting. Each dry cell drains to the same neighbour.','The sustained count also requires positive inner grades at six consecutive stations. Keys 1–4 switch views. Before enforcement shows an intermediate surface measured at the original stations. Only the three numbered candidates preserve drainage.')
$head=$head.Replace('C-053','C-055').Replace('Continuous profiles','Reach fit').Replace('C-051 · Valley sides','C-053 · Prior').Replace('<button id="restored"','<button id="control">Control · Fixed geometry</button><button id="restored"').Replace('<button id="prior">','<button id="smooth">C-051 · Valley sides</button><button id="prior">').Replace('Keys 1–4','Keys 1–6').Replace('Only the three numbered candidates preserve drainage.','The control repeats the same solver passes with fixed section geometry.').Replace('<dt>Fine texture','<dt>Continuous light contrast</dt><dd id="lit"></dd><dt>Fine texture')
if(!$v.passed){
    $head=$head.Replace('<h1>',"<p><strong>Diagnostic only. C-055 missed the slope-break requirement. Drainage, relief and texture passed.</strong></p><h1>")
}
$head=$head.Replace('</aside>', '<p>Continuous contrast requires a two-level grayscale difference between flanks and two rising sides at each of six consecutive stations.</p></aside>')
$head=$head.Replace('Smaller valleys on the eastern plain','Reach profiles on the eastern plain').Replace('<dt>Continuous light contrast','<dt>Full window · six-station breaks</dt><dd id="whole"></dd><dt>Continuous light contrast').Replace('Southeast · median relief','Southeast · median relief').Replace('Continuous light contrast','Southeast · continuous light contrast').Replace('Fine texture ·','Southeast · fine texture ·')
$full=@{}
foreach($pair in 'base:C-050','smooth:C-051','prior:C-053','control:control','restored:C-055','proposal:proposal'){
    $id,$key=$pair.Split(':')
    $full[$id]=$profiles.$key.window_runs.'6' -join ' of '
}
$head+@"
<script>
const el=id=>document.getElementById(id);
const views={
base:['../sides51/verify_r2/out/prior','35.28','4.05','24.4%','0.645'],
smooth:['../sides51/verify_r2/out/restored','36.07','4.46','17.1%','0.454'],
prior:['$run/out/prior',$(Format-PanelValues $m.prior)],
control:['$run/out/control',$(Format-PanelValues $m.control)],
restored:['$run/out/restored',$(Format-PanelValues $m.restored)],
proposal:['$run/out/unconstrained',$(Format-PanelValues $m.proposal)]
};
let active='restored', network=false;
function render(){
const [path,height,rise,paired,fine]=views[active];
const raw=active==='proposal';
const show=network&&!raw;
el('map').src=path+(show?'_network':'')+'.png';
el('caption').textContent=el(active).textContent+(raw?' · Diagnostic only':show?' · Drainage overlay':'');
el('network').disabled=raw;
el('network').textContent=show?'Hide drainage':'Show drainage';
for(const id of Object.keys(views))el(id).setAttribute('aria-pressed',String(id===active));
el('network').setAttribute('aria-pressed',String(show));
el('height').textContent=height+' m';
el('flat').textContent=rise+' m';
el('paired').textContent=paired;
el('residual').textContent=fine+' m';
const counts={base:82,smooth:39,prior:221,control:$($profiles.control.runs[0]),restored:$($profiles.'C-055'.runs[0]),proposal:1417};
const lit={base:594,smooth:958,prior:1011,control:$($m.control.continuity.counts.'2'),restored:$($m.restored.continuity.counts.'2'),proposal:1287};
const full=$($full|ConvertTo-Json -Compress);
el('whole').textContent=full[active];
el('lit').textContent=lit[active].toLocaleString()+' of 3,620';
el('runs').textContent=counts[active].toLocaleString()+' of 3,620';
el('links').textContent=raw?($($m.proposal.changed_links)).toLocaleString():'0';
}
for(const id of Object.keys(views))el(id).onclick=()=>{active=id;render()};
window.addEventListener('keydown',e=>{if(/^[1-6]$/.test(e.key)){active=Object.keys(views)[Number(e.key)-1];render()}});
el('network').onclick=()=>{network=!network;render()};render();
</script></html>
"@ | Set-Content COMPARE.html
