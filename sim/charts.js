'use strict';
function charts(model) {
 const d=model.defaults, ink='#122F39', gray='#536970', pale='#DCE5E5', teal='#00796F',coral='#C45025';
 const colors=['#E0F1F0','#9DD5C7','#F7DC91','#F3AB5D','#DE673D','#A32C27'];
 const bins=[0,10,50,200,500,1000];
 const svg=(w,h,body,label)=>'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+label+'"><g font-family="Helvetica Neue,Arial,sans-serif">'+body+'</g></svg>';
 const txt=(x,y,t,size=13,col=gray,weight=400,anchor='start')=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+col+'" font-weight="'+weight+'" text-anchor="'+anchor+'">'+t+'</text>';
 const rect=(x,y,w,h,c,r=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'" rx="'+r+'"/>';
 const line=(x,y,u,v,c=pale,w=1)=>'<path d="M'+x+' '+y+' L'+u+' '+v+'" stroke="'+c+'" stroke-width="'+w+'"/>';
 const point=(x,y,r=5)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" stroke="white" stroke-width="2" fill="'+ink+'"/>';
 function heat(p){
   const plain=model.thermal(p,false),cut=model.thermal(p,true);
   const W=488,H=198,X=i=>48+i/45*W;
   const low=20,high=Math.ceil(Math.max(plain.peak,cut.peak,p.hot,40)/5)*5+5;
   const Y=t=>263-H*(t-low)/(high-low);
   let a=rect(0,0,560,345,'#fff');
   for (const [x,col,title] of [[48,gray,'Port'],[166,coral,'Full copper'],[350,teal,'Slotted board']]){
     a+=line(x,19,x+22,19,col,3)+txt(x+30,24,title,15,ink,500);
   }
   a+=rect(X(10),65,X(30)-X(10),H,'#F1F4F5');
   for(let j=low;j<=high;j+=5)a+=line(48,Y(j),536,Y(j))+txt(38,Y(j)+5,j+'°',14,gray,400,'end');
   for(let t of [0,5,10,15,20,25,30,35,40,45])a+=txt(X(t),284,t,14,gray,400,'middle');
   for(const [i,label] of [[5,'IDLE'],[20,'LOAD'],[37.5,'COOLDOWN']])a+=txt(X(i),55,label,11,gray,600,'middle');
   for(const [rows,c,key] of [[plain.rows,gray,'port'],[plain.rows,coral,'sensor'],[cut.rows,teal,'sensor']]){
     const path=rows.filter((r,i)=>i%2===0).map((r,i)=>(i===0?'M':'L')+X(r.t/60).toFixed(2)+' '+Y(r[key]).toFixed(2)).join(' ');
     a+='<path d="'+path+'" fill="none" stroke="'+c+'" stroke-linejoin="round" stroke-linecap="round" stroke-width="'+(key==='port'?'2" stroke-dasharray="4 5':'3')+'"/>';
   }
   a+=txt(292,315,'Minutes since plug-in  /  temperature in °C',14,gray,400,'middle');
   return svg(560,345,a,'Port and sensor temperature during a simulated load cycle');
 }
 function map(p){
   let a=rect(0,0,560,345,'#fff');
   const X=v=>53+(v-5)*15.8,Y=v=>262-(v-25)*5.6;
   a+=txt(53,23,'Nose height above desk (cm)',15,ink,500);
   a+=txt(527,23,'Extra CO₂ at sensor',14,gray,400,'end');
   a+='<g shape-rendering="crispEdges">';
   for(let i=0;i<35;i++){
     const field=model.path({...p,height:(25.5+i)/100,back:0},12,.006);
     let start=0,previous;
     for(let j=0;j<60;j++){
       const v=model.sample(field,p.sensorX,p.portY+(.0525+.005*j));
       const color=colors[bins.filter(b=>v>=b).length-1];
       if(j && previous!==color){
         a+=rect(+X(5+.5*start).toFixed(1),+Y(i+26).toFixed(1),+((j-start)*7.9+.14).toFixed(2),5.74,previous);
         start=j;
       }
       previous=color;
     }
     a+=rect(+X(5+.5*start).toFixed(1),+Y(i+26).toFixed(1),+((60-start)*7.9).toFixed(2),5.74,previous);
   }
   a+='</g>';
   for(let k=25;k<=60;k+=5)a+=txt(42,Y(k)+5,k,14,gray,400,'end');
   for(let k=5;k<=35;k+=5)a+=txt(X(k),282,k,14,gray,400,'middle');
   const x=X(p.back*100),y=Y(p.height*100);
   a+=line(x,66,x,262,'#173E4E',.7)+line(53,y,527,y,'#173E4E',.7)+point(x,y,6);
   a+=txt(290,304,'Horizontal setback from front edge (cm)',14,gray,400,'middle');
   for(let i=0;i<6;i++){
     let px=53+i*78;
     a+=rect(px,320,15,14,colors[i],2)+txt(px+20,332,['&lt;10','10+','50+','200+','500+','1k+ ppm'][i],13,ink,500);
   }
   return svg(560,345,a,'Direct nasal breath excess by seated position. Larger values are warmer colors.');
 }
 function poster(){
   const a=model.thermal(d,false), b=model.thermal(d,true), u=model.breath(), v=model.breath({height:.32,back:.09});
   const embed=(s,x)=>s.replace('<svg ','<svg x="'+x+'" y="241" ');
   let s=rect(0,0,1260,716,'#F2F5F3')+txt(38,47,'PORTSIDE    /    01     •     SIMULATION',15,teal,700)+txt(1222,47,'13-inch M2 Air    /    USB-C    /    SCD40',16,gray,400,'end');
   s+=txt(38,101,'How much can the laptop and its user change the reading?',36,ink,700);
   for(const x of [36,642])s+=rect(x,134,582,515,'#fff',14);
   s+=txt(58,173,'Heat from the port',24,ink,700)+txt(664,173,'Breath reaching the left port',24,ink,700);
   s+=txt(58,211,a.swing.toFixed(1)+' °C  →  '+b.swing.toFixed(1)+' °C',24,teal,700)+txt(260,210,'sensor swing with a PCB slot',16);
   s+=txt(664,211,'+'+Math.round(u.extra)+' ppm',23,teal,700)+txt(773,210,'upright',16)+txt(882,211,'+'+Math.round(v.extra)+' ppm',23,coral,700)+txt(1004,210,'leaning in',16);
   s+=embed(heat(d),47)+embed(map(d),653);
   s+=txt(58,603,'The slot also raises idle temperature by '+(b.idle-a.idle).toFixed(1)+' °C.',16,ink,500)+txt(58,628,'Port sweep from 26 to 40 °C. Room at 22 °C.',15);
   s+=txt(664,603,'Dot marks upright. Leaning in moves to 9 cm back, 32 cm high.',15,ink,500)+txt(664,628,'Fixed 45° down, 0.66 L per breath, still air. Results vary widely.',15);
   s+=txt(38,687,'Screening estimates only. Temperature does not convert directly to CO₂ error. The map excludes recirculated air.',16,gray,500);
   return svg(1260,716,s,'Portside thermal and breath sensitivity study');
 }
 return {heat,map,poster};
}
if(typeof module!=='undefined')module.exports=charts;
