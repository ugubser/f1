// Monza close-up model. +X is forward and +Z is the driver's right.
// Surfaces are built once per team, shared between drivers and camera tiles.
import {MeshBatch} from './mesh-batch.js';
import {paintLivery,panels} from './livery.js';

const carbon=0x191b23, rubber=0x202027, black=0x090b11, steel=0x72767c, white=0xffffff;
const pi=Math.PI, sides=[-1,1], mix=(a,b,u)=>a+(b-a)*u;
const profile=(keys,u)=>{
  const t=u*(keys.length-1),i=Math.min(keys.length-2,Math.floor(t));
  return keys[i].map((x,j)=>mix(x,keys[i+1][j],t-i));
};
export function carGeometry(T,team) {
  const ferrari=team==='ferrari',paint=ferrari?0xdb0820:0xff8200;
  const b=new MeshBatch(T,2048,1024,[1950,252]);
  const skin=(name,n,m,fn,flip)=>b.surface(n,m,fn,white,panels[name],flip);
  // Rounded rectangular sections [station, centre height, half height, half width, lateral centre].
  const loft=(keys,col,side=1,round=.67)=>{
    const power=x=>Math.sign(x)*Math.pow(Math.abs(x),round);
    b.surface(keys.length-1,24,(u,v)=>{
      const [x,y,h,w,z=0]=profile(keys,u);
      return [x,y+h*power(Math.cos(v*2*pi)),side*(z+w*power(Math.sin(v*2*pi)))];
    },col);
  };
  const sphere=(pos,size,col)=>b.append(new T.SphereGeometry(1,20,12).scale(...size).translate(...pos),col);
  const nose=[[.54,.636,.34],[.91,.617,.30],[1.31,.566,.24],[1.85,.456,.178],[2.35,.333,.125],[2.68,.24,.099],[2.757,.197,.067]];
  loft(nose.map(([x,y,w])=>[x,y*.66,y*.33,w]),ferrari?paint:carbon);
  skin('nose',10,nose.length-1,(u,v)=>{
    const [x,y,w]=profile(nose,v),a=u*2-1;
    return [x,y+.005-.032*a*a*y,w*a];
  });
  loft([[-2.33,.36,.08,.1],[-1.62,.38,.22,.28],[-.51,.38,.30,.365],[.19,.37,.271,.39],[.65,.36,.27,.34],[1.3,.38,.17,.235]],ferrari?paint:carbon);
  // Exposed cockpit, steering wheel, visor and halo.
  sphere([.012,.627,0],[.477,.073,.285],black);
  sphere([-.105,.746,0],[.168,.181,.162],ferrari?0x282832:0xceff27);
  sphere([-.049,.772,0],[.14,.084,.163],0x223451);
  b.box([.29,.676,0],[.054,.151,.293],carbon,[0,0,-.24]);
  b.box([.258,.70,0],[.008,.063,.114],0x28404a);
  for(let i=-4;i<5;i++)b.box([.249,.751,i*.014],[.008,.012,.01],i<0?0x54e888:0xff4435);
  const halo=p=>[.56*Math.cos(p)-.021,.904-.073*Math.abs(p)/pi,.346*Math.sin(p)];
  for(let i=-16;i<16;i++)b.rod(halo(i*.126),halo((i+1)*.126),.031,ferrari?paint:carbon,10);
  b.rod([.603,.594,0],halo(0),.027,paint);
  // Air intake and shark fin, including the thin tail running into the exhaust.
  loft([[-2.24,.49,.089,.153],[-1.85,.55,.094,.178],[-1.34,.56,.121,.21],[-.82,.62,.132,.201],[-.52,.679,.13,.173],[-.37,.944,.135,.149]],ferrari?paint:carbon);
  sphere([-.366,.956,0],[.041,.111,.127],black);
  b.rod([-.52,1.054,0],[-.52,1.184,0],.023,carbon);
  b.box([-.52,1.183,0],[.078,.039,.286],carbon);
  b.box([-.57,.31,0],[2.22,.44,.48],carbon);
  b.box([-.44,.083,0],[3.13,.055,1.73],carbon);
  for(const s of sides){
    const cover=[[-2.13,.726,.43,.199],[-1.78,.807,.398,.265],[-1.35,.912,.416,.332],[-.98,1.013,.477,.316],[-.69,1.094,.516,.297],[-.418,1.093,.554,.23]];
    skin('cover',5,8,(u,v)=>{
      const [x,top,base,z]=profile(cover,u);
      return [x,mix(top,base,v),s*(.005+(z-.005)*Math.sin(1.72*Math.pow(v,.58)))];
    },s<0);
    b.surface(5,2,(u,v)=>{const [x,top]=profile(cover,u);return [x,top+.004,s*v*.009];},paint);
    b.surface(5,2,(u,v)=>{const [x,,base,z]=profile(cover,u);return [x,mix(base,.34,v),s*mix(z*.99,.134,v)];},paint);
    b.surface(8,3,(u,v)=>[-.418,mix(1.093,.554,u),s*v*(.005+.225*Math.sin(1.72*Math.pow(u,.58)))],paint);
    skin('fin',4,3,(u,v)=>[-2.117+.447*u,.737+.1*u-v*.131,s*(.086+.151*Math.sqrt(v)+u*.079)],s<0);

    skin('flank',5,3,(u,v)=>[.347+.899*u,.636-.061*u-.145*v,s*(.369-.114*u+.015*Math.sin(v*pi))],s<0);
    // Inlet lip, undercut, sloping sidepod shoulder. Keep the decals on the curved skin.
    const pod=[[-1.6,.36,.204,.435],[-1.26,.42,.171,.574],[-.89,.494,.155,.705],[-.48,.56,.139,.812],[-.13,.608,.209,.877],[.205,.633,.322,.903],[.42,.614,.443,.856]];
    skin('pod',6,10,(u,v)=>{
      const [x,top,base,z]=profile(pod,u);
      return [x,mix(top,base,v),s*(z-.066+.083*Math.sin(v*pi)-v*v*.076)];
    },s<0);
    b.surface(6,6,(u,v)=>{
      const [x,top,,z]=profile(pod,u);
      return [x,top+.045*Math.sin(v*pi),s*mix(.178,z-.066,v)];
    },paint);
    b.surface(6,3,(u,v)=>{
      const [x,,base,z]=profile(pod,u);
      return [x,mix(base,.1,v),s*mix(z-.142,.222,v)];
    },carbon);
    sphere([.402,.512,s*.561],[.056,.092,.248],black);
    b.rod([.421,.616,s*.315],[.421,.616,s*.816],.017,paint);
    b.rod([.242,.526,s*.345],[.363,.729,s*.642],.014,carbon);
    b.box([.395,.741,s*.642],[.103,.069,.235],ferrari?paint:carbon);
    b.box([.342,.742,s*.642],[.004,.047,.197],steel);
    skin('mirror',1,1,(u,v)=>[.448,.774-.066*v,s*(.528+.225*u)],s>0);
    skin('halo',8,1,(u,v)=>{
      const [x,y,z]=halo(1.31+u*.64);
      return [x,y+.024-v*.05,s*(z+.032)];
    },s>0);
    // Floor fences and aero strakes.
    b.rod([-1.52,.118,s*.813],[.887,.118,s*.859],.022,carbon);
    skin('floor',2,1,(u,v)=>[.14+.65*u,.169+.07*u-.107*v,s*(.872+.022*u)],s<0);
    for(let i=0;i<4;i++)b.box([.68,.143,s*(.48+i*.107)],[.54,.131,.014],carbon,[0,-s*.22,.12]);
    for(const x of [-1.83,1.74]){
      const rear=x<0, width=rear?.406:.324, z=s*(.994-width/2),rad=.36;
      // Rounded shoulders, recessed sidewall, non-glossy slick tread.
      const cross=[[0,-.5],[.308,-.5],[.345,-.46],[.357,-.38],[.36,-.26],[.36,.26],[.357,.38],[.345,.46],[.319,.5],[0,.5]];
      b.surface(56,cross.length-1,(u,v,i,j)=>{
        const [r,a]=cross[j];return [x+r*Math.cos(2*pi*u),rad+r*Math.sin(2*pi*u),z+s*a*width];
      },rubber);
      const face=new T.CircleGeometry(.338,56);
      const uv=face.attributes.uv;
      for(let i=0;i<uv.count;i++)uv.setY(i,1-uv.getY(i));
      b.append(face.translate(x,rad,s*.996),white,panels.wheel,s<0);
      for(const y of [.218,.428])for(const dx of [-.384,.346])
        b.rod([x+dx,y+.048,s*.183],[x,y,s*.772],.018,carbon);
      b.rod([x-.255,.55,s*.315],[x,.243,s*.705],.02,carbon);
      b.rod([x+.074,.33,s*.201],[x+.091,.34,s*.71],.016,steel);
      if(!rear)b.surface(20,2,(u,v)=>[x+.378*Math.sin((u-.45)*1.84),rad+.378*Math.cos((u-.45)*1.84),s*(.666+.065*v)],carbon);
    }
    // Front wing endplates and drooping rear wing endplates.
    b.box([2.51,.18,s*.979],[.551,.228,.018],carbon);
    skin('tip',2,2,(u,v)=>[2.27+.468*u,.298-.074*u-.125*v,s*.99],s<0);
    const end=(u,v)=>[-2.754+.445*u+.084*v,.951-.05*u-.415*v,s*(.505-.063*v+.021*Math.sin(pi*v))];
    skin('end',5,4,end,s<0);
    b.surface(5,4,(u,v)=>{const p=end(u,v);p[2]-=s*.009;return p;},carbon);
    b.rod([-2.52,.54,s*.449],[-2.31,.404,s*.264],.026,carbon);
    b.rod([-2.46,.465,s*.096],[-2.537,.83,s*.096],.021,carbon);
  }
  // Four swept aerofoils with raised inner shoulders.
  for(let i=0;i<4;i++){
    const p=(u,v)=>{const a=u*2-1;return [2.765-.137*i-.125*v-.087*a*a,.084+.042*i+.036*v+.049*Math.sin(a*2*pi)**2,.978*a];};
    b.surface(40,3,p,i===1?paint:carbon);
    if(i===3)skin('front',40,3,(u,v)=>{const a=p(u,v);a[1]+=.003;return a;});
  }
  b.surface(32,5,(u,v)=>[-2.355-.326*v,.777+.094*v+.076*(2*u-1)**6,(u-.5)*1.014],carbon);
  const flap=(u,v)=>[-2.759+.211*v,.993-.144*v+.021*(2*u-1)**6,(u-.5)*1.018];
  if(ferrari)b.surface(32,3,flap,carbon);
  else skin('rear',32,3,flap);
  skin('front',32,3,(u,v)=>{const p=flap(1-u,v);p[1]+=.008;return p;});
  b.box([-2.419,.214,0],[.492,.059,1.002],carbon,[0,0,-.278]);
  for(let i=-4;i<=4;i++)b.box([-2.4,.148,i*.117],[.512,.157,.014],carbon,[0,0,-.143]);
  b.rod([-2.382,.502,0],[-2.159,.492,0],.092,steel,24);
  b.rod([-2.389,.502,0],[-2.38,.502,0],.079,black,24);
  b.box([-2.59,.363,0],[.162,.164,.114],black);
  for(let i=-1;i<=1;i++)for(let j=-2;j<=2;j++)b.box([-2.675,.361+j*.026,i*.029],[.014,.019,.021],0xc93325);
  return b.geometry();
}

export function carMaterial(T,team,number,compound){
  const canvas=document.createElement('canvas');canvas.width=2048;canvas.height=1024;
  paintLivery(canvas.getContext('2d'),team,number,compound);
  const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
  return new T.MeshPhongMaterial({vertexColors:true,map,side:T.DoubleSide,specular:0x35333b,shininess:32});
}
