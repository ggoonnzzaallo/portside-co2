/* Portside | SI internally. No dependencies. All defaults are scenarios. */
'use strict';
const Portside = (() => {
  const PI=Math.PI, RAD=PI/180;
  const defaults = Object.freeze({
    room:22, idle:26, hot:40, contact:0.025, convection:1, warmAir:0.05,
    sensorW:0.0495, boardW:0.035, gap:0.004, bypass:0.0006,
    height:0.47, back:0.20, lateral:0, portY:0.165, sensorX:-0.170,
    route:'nose', tilt:45, yaw:0, split:25, volume:0.66, period:4, out:2.4,
    wind:0, forward:0, alpha:0.065, spread:0.55, wall:true, background:700,
    expired:40000, tau:60, time:180, noseArea:1.18e-4, mouthArea:2.5e-4
  });
  // Two board regions coupled through copper, substrate and a parasitic path.
  function bridge(slotted,p) {
    const copper=(slotted?0.0008:0.016)*35e-6; // aggregate width across layers
    const laminate=(slotted?0.002:0.012)*0.001;
    return (390*copper+0.30*laminate)/p.gap+p.bypass;
  }
  function thermal(input={},slotted=true,dt=0.5){
    const p={...defaults,...input}, k=bridge(slotted,p), h=p.convection;
    const c=[0.50,0.90,0.55]; // PCB near plug, sensor+island, plastic housing, J/K
    const rows=[];
    let B=0,S=0,H=0,port=p.idle-p.room,netEnergy=0,error=0;
    const stepCount=Math.round(2700/dt), every=Math.round(5/dt);
    for(let i=0;i<=stepCount;i++){
      const t=i*dt;
      if(i%every===0)rows.push({t,port:p.room+port,board:p.room+B,sensor:p.room+S,shell:p.room+H});
      if(i===stepCount) break;
      const air=p.warmAir*port;
      const contact=p.contact*(port-B), flow=k*(B-S), bh=0.006*(B-H), sh=0.003*(S-H);
      const bLoss=0.0015*h*(B-air), sLoss=0.0035*h*(S-air), hLoss=0.010*h*(H-air);
      B+=dt*(p.boardW+contact-flow-bh-bLoss)/c[0];
      S+=dt*(p.sensorW+flow-sh-sLoss)/c[1];
      H+=dt*(bh+sh-hLoss)/c[2];
      netEnergy+=dt*(p.boardW+p.sensorW+contact-bLoss-sLoss-hLoss);
      error=Math.max(error,Math.abs(netEnergy-B*c[0]-S*c[1]-H*c[2]));
      const target=(t>=600&&t<1800?p.hot:p.idle)-p.room;
      port=target+(port-target)*Math.exp(-dt/150);
    }
    const at=t=>rows[t/5].sensor;
    return {rows, k, error, idle:at(600), loaded:at(1800), swing:at(1800)-at(600),
            peak:Math.max(...rows.map(r=>r.sensor)),recovered:at(2700)};
  }
  // Quasi-steady buoyant jets with a half-sine source. Integrate the tracer
  // residence density in 3D to find long-run mean local excess at a point.
  function path(input={},n=24,ds=0.003) {
    const p={...defaults,...input}, nose=p.route==='nose', jets=nose?2:1;
    const area=nose?p.noseArea:p.mouthArea;
    const g0=p.gPrime??9.81*((nose?32:34)-p.room)/(273.15+p.room);
    const weights=Array.from({length:n},(_,i)=>Math.sin((i+.5)*PI/n));
    const sum=weights.reduce((a,b)=>a+b,0);
    const floor=0.006, paths=[];
    for(let j=0;j<jets;j++){
      const sign=nose?(2*j-1):0, yaw=(p.yaw+sign*p.split)*RAD, tilt=p.tilt*RAD;
      for(const w of weights){
        const fraction=w/sum/jets, q0=p.volume*0.001*fraction*n/p.out;
        const u0=q0/area, rate=p.volume*0.001*fraction/p.period;
        let x=p.lateral+sign*0.009,y=-p.back,z=p.height;
        let q=q0,mx=q0*u0*Math.cos(tilt)*Math.sin(yaw),
            my=q0*u0*Math.cos(tilt)*Math.cos(yaw), mz=-q0*u0*Math.sin(tilt);
        let elapsed=0,hit=false,lowest=z,points=[];
        for(let i=0;i<Math.ceil(1.8/ds)&&elapsed<12;i++){
          const u=mx/q,v=my/q,a=mz/q, speed=Math.hypot(u,v,a);
          if(speed<1e-6)break;
          const b=Math.sqrt(q/(PI*speed)), sigma=p.spread*b;
          const dl=Math.min(ds,0.8*b), dt=dl/speed;
          const X=x+u*dt,Y=y+v*dt,Z=z+a*dt;
          const clipped=p.wall&&Z<floor;
          const zz=clipped?floor:Z;
          const amp=(p.expired-p.background)*rate*dt/((2*PI)**1.5*sigma**3);
          points.push({x:(x+X)/2,y:(y+Y)/2,z:(z+zz)/2,sigma,amp,time:elapsed+dt/2});
          const dq=2*PI*b*p.alpha*Math.hypot(u-p.wind,v-p.forward,a)*dl;
          mx+=p.wind*dq; my+=p.forward*dq; mz+=g0*q0*dt;
          if(clipped){mz=Math.max(mz,0);hit=true;}
          q+=dq;elapsed+=dt;x=X;y=Y;z=zz;lowest=Math.min(z,lowest);
          if(z>p.height+0.4)break;
        }
        paths.push({points,hit,lowest,rate});
      }
    }
    return {paths,p,floor};
  }
  function sample(field, x=field.p.sensorX,y=field.p.portY,z=field.floor+0.002) {
    let excess=0;
    const mirror=field.p.wall;
    for(const line of field.paths)for(const a of line.points){
      const d2=(a.x-x)**2+(a.y-y)**2, k=0.5/a.sigma**2;
      const r=(d2+(a.z-z)**2)*k;
      if(r>35)continue;
      excess+=a.amp*(Math.exp(-r)+(mirror?Math.exp(-k*(d2+(a.z+z-2*field.floor)**2)):0));
    }
    return excess;
  }
  function breath(input={},n=24,ds=.003){
    const field=path(input,n,ds),p=field.p, extra=sample(field);
    return {extra,indicated:extra*(1-Math.exp(-p.time/p.tau)),
      distance:Math.hypot(p.sensorX-p.lateral,p.back+p.portY,p.height-field.floor-.002),
      lowest:Math.min(...field.paths.map(l=>l.lowest)),
      hit:field.paths.some(l=>l.hit)};
  }
  const scenarios=[
    ['Upright',{}],
    ['Leaning in',{height:.32,back:.09}],
    ['Quiet, 0.50 L',{volume:.50}],
    ['Turned left',{height:.32,back:.09,yaw:-20}],
    ['Deeper breaths',{volume:1.0}],
    ['Across desk',{wind:-.08}],
    ['Mouth, forward',{route:'mouth',tilt:14}],
    ['Mouth, down left',{route:'mouth',tilt:48,yaw:-30,height:.32,back:.09}]
  ];
  return {defaults,thermal,path,sample,breath,scenarios};
})();
if(typeof module!=='undefined') module.exports=Portside;
