// Run from the repository root with node hardware/sensitivity.js
'use strict';
const {thermal, breath, defaults:p} = require('../sim/model');
const assert = require('node:assert/strict');
const deg=r=>180*Math.atan(r)/Math.PI;
const ppmPerFraction=p.expired-p.background;
const dT=32-p.room;
const rise=ppm=>ppm*dT/ppmPerFraction;
const leaning={height:.32,back:.09};
const a0X=-.179; // assumed half body + exposed portion of plug + 24 mm
for(const sensorX of [p.sensorX,a0X]){
  console.log('Inlet x (mm)', sensorX*1e3, 'bearing from nose center / left nostril, upright (deg)',
    deg(-sensorX/(p.back+p.portY)).toFixed(2),deg((-sensorX-.009)/(p.back+p.portY)).toFixed(2));
  console.log('Per-side yaw (deg), upright (ppm, K), leaning (ppm, K)');
  for(const split of [10,15,20,25,30,35,40]){
    const row=[{},leaning].map(posture=>{
      const ppm=breath({...posture,split,sensorX}).extra;
      return [Math.round(ppm),rise(ppm).toFixed(3)];
    });
    console.log(split,...row);
  }
}
console.log('Exhaled sensible heat relative to room (W)',1.2*1005*p.volume*.001/p.period*dT);
// Effective parallel cross sections at the slot. Omit small variations in copper plating.
const kA = 390*(.00032*35e-6 + .00114*18e-6) + .30*.0028*.0008;
const oldKA = 390*.0008*35e-6 + .30*.002*.001;
for (const Lmm of [1.2,1.89,4]) {
  // Re-express kA/L using the reference solver's fixed section and equivalent length.
  const gap=(Lmm/1000)*oldKA/kA;
  for (const sensorA of [.015,.0032]){
    const bridgeA=.010;
    const input={gap,sensorW:3.3*sensorA,boardW:3.3*bridgeA+(5-3.3)*(sensorA+bridgeA)};
    const run=thermal(input), host=thermal({...input,sensorW:0,boardW:0}), self=thermal({...input,idle:p.room,hot:p.room});
    assert(Math.abs(run.k-(kA/(Lmm*.001)+p.bypass))<1e-10);
    assert(Math.abs(run.loaded-(self.loaded+host.loaded-p.room))<1e-6);
    assert(run.error<1e-8);
    const flow=t=>{const r=run.rows.find(x=>x.t===t);return 1000*p.contact*(r.port-r.board)};
    const values=[Lmm,run.k*1000,(input.boardW+input.sensorW)*1000,run.idle,run.loaded,run.swing,host.loaded-p.room,self.loaded-p.room,flow(600),flow(1800)];
    console.log('L mm, G mW/K, total mW, sensor C at 10 and 30 min, swing K, host and self K at 30 min, port mW at 10 and 30 min');
    console.log(values.map(a=>a.toFixed(2)).join(', '));
  }
}
// Distinguish the bearing in plan from the angle between a 3D line and a vertical plane.
const rad=Math.PI/180;
const literal=Math.asin(Math.sin(25*rad)/Math.cos(45*rad))/rad;
const projected=Math.atan(Math.cos(25*rad)*Math.tan(45*rad))/rad;
for (const [split,tilt] of [[25,45],[literal,45],[25,projected]]){
  console.log('Yaw, depression, upright ppm, leaning ppm',split,tilt,
    breath({split,tilt}).extra,breath({...leaning,split,tilt}).extra);
}
const peak=require('../sim/model').path().paths.filter(l=>l.points[0].x<0).sort((a,b)=>b.rate-a.rate)[0];
const near=peak.points.reduce((a,b)=>Math.abs(b.y-p.portY)<Math.abs(a.y-p.portY)?b:a);
console.log('Peak phase at original inlet y, lateral offset and height above inlet (mm)',
  (near.x-p.sensorX)*1000,(near.z-.008)*1000);
