// Run from any directory with Node 18+.
'use strict';
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const {thermal,breath,defaults:d,path:trace,sample,scenarios}=require('./model');
const out=path.join(__dirname,'../results');
fs.mkdirSync(out,{recursive:true});
const save=(name,rows)=>fs.writeFileSync(path.join(out,name+'.csv'),rows.map(row=>row.map(x=>typeof x==='number'?+x.toFixed(5):JSON.stringify(x)).join(',')).join('\n')+'\n');
const arr=(...a)=>a.reduce((acc,row)=>acc.flatMap(z=>row.map(v=>z.concat([v]))),[[]]);
const quant=(a,q)=>a.slice().sort((a,b)=>a-b)[Math.round(q*(a.length-1))];
const stats=(a)=>[0,.1,.5,.9,1].map(q=>+quant(a,q).toFixed(2));
const plain=thermal({},false), slot=thermal();
save('transient',[['time_s','port_C','plain_sensor_C','split_sensor_C','plain_plug_board_C','split_plug_board_C','plain_case_C','split_case_C'],...plain.rows.map((r,i)=>{
  const t=slot.rows[i];return [r.t,r.port,r.sensor,t.sensor,r.board,t.board,r.shell,t.shell];
})]);
const heat=[];
for(const [contact,convection,warmAir,bypass,gap] of arr([.008,.025,.080],[.7,1,1.4],[0,.05,.15],[.0002,.0006,.002],[.003,.004,.005])){
  const p={contact,convection,warmAir,bypass,gap};
  const a=thermal(p,false),b=thermal(p),noLoad=thermal({...p,hot:d.idle});
  assert(a.error<1e-8&&b.error<1e-8);
  heat.push([contact,convection,warmAir,bypass,gap,a.swing,b.swing,100*(1-b.swing/a.swing),b.loaded-noLoad.loaded]);
}
save('heat_sweep',[['contact_W_K','cooling_multiplier','warm_air_fraction','bypass_W_K','length_m','plain_swing_K','split_swing_K','swing_reduction_percent','split_vs_idle_control_K'],...heat]);
const cases=[];
for (const [label,p] of scenarios){
  const a=breath(p),b=breath(p,48,.0015),c={...d,...p};
  assert(Math.abs(a.extra-b.extra)<Math.max(2,0.04*b.extra));
  cases.push([label,c.route,c.height,c.back,c.volume,c.tilt,c.yaw,c.wind,a.distance,a.extra,a.indicated,b.extra,a.hit]);
}
save('postures',[['case','route','height_m','back_m','volume_L','tilt_deg','yaw_deg','crosswind_m_s','face_to_sensor_m','direct_excess_ppm','after_180s_ppm','refined_excess_ppm','touches_plane'],...cases]);
const angles=[];
for(const [label,p] of scenarios.slice(0,2)){
  for(const tilt of [35,40,45,50,55]){
    const a=breath({...p,tilt}), b=breath({...p,tilt,wall:false});
    angles.push([label,tilt,a.extra,b.extra]);
  }
}
save('angles',[['posture','tilt_deg','plane_ppm','free_jet_ppm'],...angles]);
const grid=[];
for(const [label,p] of scenarios.slice(0,2)){
  for(const [volume,tilt,yaw,wind,alpha] of arr([.50,.66,.85],[35,40,45,50,55],[-15,0,15],[-.05,0,.05],[.05,.065,.08])){
    const f=trace({...p,volume,tilt,yaw,wind,alpha},24,.003);
    const values=[sample(f),sample(f,d.sensorX,.18),sample(f,-.55,.165)];
    assert(values.every(x=>isFinite(x)&&x>=0));
    grid.push([label,volume,tilt,yaw,wind,alpha,...values]);
  }
}
save('breath_sweep',[['posture','volume_L','tilt_deg','yaw_deg','crosswind_m_s','entrainment','port_ppm','15mm_rearward_ppm','desk_55cm_left_ppm'],...grid]);
console.log('Thermal baseline & slotted',...[plain,slot].map(({idle,loaded,swing})=>[idle,loaded,swing]));
console.log('Thermal grid [min,p10,median,p90,max]',...[5,6,7].map(i=>stats(heat.map(row=>row[i]))));
console.log('Excess at equilibrium and 180s, then refined equilibrium',cases.map(r=>[r[0],...r.slice(9,12)]));
for (const [label] of scenarios.slice(0,2)) {
  const data=grid.filter(r=>r[0]===label);
  for(let i=6;i<=8;i++){
    const v=data.map(r=>r[i]);
    console.log(label,i,stats(v),'>50 ppm',v.filter(e=>e>50).length,'of',v.length);
  }
}
// Energy balance, steady system, superposition, mesh and symmetry checks.
for (const cut of [true,false]){
  const a=thermal({},cut),fine=thermal({},cut,.25);
  assert(Math.max(...a.rows.map((r,i)=>Math.abs(r.sensor-fine.rows[i].sensor)))<.03);
  const zero=thermal({hot:22,idle:22,boardW:0,sensorW:0},cut);
  assert(zero.rows.every(r=>r.sensor===22));
  const noHost=thermal({hot:22,idle:22},cut);
  const noPower=thermal({sensorW:0,boardW:0},cut);
  assert(Math.abs(noHost.loaded+noPower.loaded-d.room-a.loaded)<1e-8);
  console.log('Sensor rise excluding port, then port-only under load',cut,noHost.loaded-22,noPower.loaded-22);
}
const sym=trace();
assert(Math.abs(sample(sym)-sample(sym,-d.sensorX))<1e-8);
assert(Math.abs(sym.paths.reduce((v,l)=>v+l.rate,0)-.001*d.volume/d.period)<1e-12);
assert(breath({expired:d.background}).extra===0);
assert(breath({time:0}).indicated===0);
const bench=trace({wall:false,volume:1,gPrime:.415},48,.0015);
const depth=bench.paths.reduce((v,l)=>v+(d.height-l.lowest)*l.rate,0)*4000;
console.log('Free-jet check, flux-weighted individual maximum drops (m)',depth);
assert(depth>.30&&depth<.50);
console.log('Model checks passed');
const counts=[6,7,8].map(i=>grid.filter(row=>row[i]>50).length);
console.log('Above 50 ppm at each location',counts,'out of',grid.length);
const chart=require('./charts')(require('./model'));
fs.writeFileSync(path.join(out,'overview.svg'),chart.poster()+'\n');
const template=path.join(__dirname,'report.html');
if(fs.existsSync(template)){
  const dist=path.join(__dirname,'../dist');
  fs.mkdirSync(dist,{recursive:true});
  const html=fs.readFileSync(template,'utf8')
    .replace('/*MODEL*/',()=>fs.readFileSync(path.join(__dirname,'model.js'),'utf8'))
    .replace('/*CHARTS*/',()=>fs.readFileSync(path.join(__dirname,'charts.js'),'utf8'))
    .replace('/*COUNTS*/',JSON.stringify([...counts,grid.length]));
  fs.writeFileSync(path.join(dist,'Portside.html'),html);
}
