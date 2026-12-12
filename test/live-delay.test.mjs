import {test} from 'node:test';
import assert from 'node:assert/strict';
import {deflateRawSync} from 'node:zlib';
import {LiveDelay,MAX_LIVE_DELAY_MS} from '../live-delay.mjs';
import {LiveState} from '../live-state.mjs';
import {F1LiveClient} from '../f1-live.mjs';
import {ViewService} from '../services/views.mjs';
import {MotionBuffer} from '../public/motion-buffer.js';
import {fakeLive} from './fixtures.mjs';
const base=Date.parse('2026-11-22T06:00:00Z'),utc=ms=>new Date(base+ms).toISOString();
const zip=value=>deflateRawSync(Buffer.from(JSON.stringify(value))).toString('base64');
const position=(ms,x)=>({Position:[{Timestamp:utc(ms),Entries:{16:{X:x,Y:0,Z:0}}}]});
function journal(options={}){let now=base;const delay=new LiveDelay({now:()=>now,connection:{state:'disconnected',message:'Off'},...options});return {delay,at:ms=>{now=base+ms;}};}
const apply=(delay,topic,patch,ms)=>delay.record({type:'apply',topic,patch,utc:utc(ms),snapshot:false});

test('the real-time head applies strictly: a rejected patch is neither applied nor journaled',()=>{
  const {delay}=journal();assert.throws(()=>delay.record({type:'apply',topic:'Position.z',patch:'not compressed',utc:utc(0),snapshot:false}));assert.equal(delay.entries.length,0);assert.equal(delay.seq,0);
});
test('a delayed view sees only operations received at or before now minus its delay',()=>{
  const {delay,at}=journal();
  at(0);delay.record({type:'connection',connection:{state:'streaming',message:'On'}});apply(delay,'DriverList',{16:{Tla:'LEC'}},0);apply(delay,'Position.z',position(0,10),0);
  at(10000);apply(delay,'Position.z',position(10000,20),10000);apply(delay,'RaceControlMessages',{Messages:{0:{Utc:utc(10000),Message:'YELLOW FLAG'}}},10000);
  at(20000);apply(delay,'Position.z',position(20000,30),20000);
  at(25000);
  const late=delay.view(15000);assert.deepEqual(late.state.points.get(16).map(p=>p[1]),[10,20]);assert.equal(late.state.snapshot().events.length,1);assert.equal(late.connection.state,'streaming');
  const later=delay.view(20000);assert.deepEqual(later.state.points.get(16).map(p=>p[1]),[10]);assert.equal(later.state.snapshot().events.length,0);
  assert.equal(delay.view(26000).connection.state,'disconnected');assert.equal(delay.view(26000).state.points.size,0);
  at(30000);assert.deepEqual(delay.view(20000).state.points.get(16).map(p=>p[1]),[10,20]);
});
test('changing the delay works in both directions and copies never share mutable state',()=>{
  const {delay,at}=journal();
  for(let s=0;s<=60;s+=5){at(s*1000);apply(delay,'Position.z',position(s*1000,s),s*1000);}
  at(60000);
  const a=delay.view(30000),b=delay.view(10000),c=delay.view(45000);
  assert.equal(a.state.points.get(16).at(-1)[1],30);assert.equal(b.state.points.get(16).at(-1)[1],50);assert.equal(c.state.points.get(16).at(-1)[1],15);
  b.state.points.get(16).push([0,999,0,0]);assert.equal(a.state.points.get(16).at(-1)[1],30);assert.equal(delay.head.state.points.get(16).at(-1)[1],60,"the real-time head is untouched");
});
test('the journal is trimmed to the retention window without losing operations a delayed view still needs',()=>{
  const {delay,at}=journal({retainMs:20000,checkpointMs:5000});
  const view=()=>delay.view(20000);
  for(let s=0;s<=120;s++){at(s*1000);apply(delay,'Position.z',position(s*1000,s),s*1000);if(s===30)view();}
  assert.ok(delay.entries.length<=27,`journal holds ${delay.entries.length} entries`);assert.ok(delay.checkpoints.length<=6,`${delay.checkpoints.length} checkpoints`);
  assert.equal(view().state.points.get(16).at(-1)[1],100);assert.equal(delay.view(5000).state.points.get(16).at(-1)[1],115);
  assert.throws(()=>delay.view(20001),/retained window/);assert.throws(()=>delay.view(0),/retained window/);
});
test('explicit connect and disconnect reach delayed views immediately; idle and surplus copies are dropped',()=>{
  const {delay,at}=journal({maxViews:2,idleMs:1000});
  at(0);delay.view(30000);delay.record({type:'connection',connection:{state:'streaming',message:'On'}});apply(delay,'DriverList',{16:{Tla:'LEC'}},0);
  assert.equal(delay.view(30000).connection.state,'disconnected');
  delay.record({type:'connection',connection:{state:'disconnected',message:'Off'}});delay.catchUp();
  assert.equal(delay.entries.length,0);assert.equal(delay.view(30000).connection.state,'disconnected');assert.equal(delay.view(30000).state.snapshot().cars.length,1);
  delay.view(20000);delay.view(10000);assert.equal(delay.views.size,2);assert.equal(delay.views.has(30000),false);
  at(5000);delay.view(10000);assert.deepEqual([...delay.views.keys()],[10000]);
  assert.equal(MAX_LIVE_DELAY_MS,300000);
});
test('LiveState.clone is an independent copy of timing, laps and events',()=>{
  const state=new LiveState();state.apply('DriverList',{16:{Tla:'LEC'}},utc(0));state.apply('TimingData',{Lines:{16:{Position:'1',NumberOfLaps:1}}},utc(0));state.lapStarts.set(16,{number:2,start:base,dirty:false});
  const copy=state.clone();copy.apply('TimingData',{Lines:{16:{Position:'2'}}},utc(1000));copy.lapStarts.get(16).dirty=true;
  assert.equal(state.snapshot().cars[0].position,1);assert.equal(copy.snapshot().cars[0].position,2);assert.equal(state.lapStarts.get(16).dirty,false);
});

class MockSocket extends EventTarget{
  constructor(url,options){super();this.url=url;this.options=options;this.sent=[];this.readyState=0;MockSocket.last=this;}
  open(){this.readyState=1;this.dispatchEvent(new Event('open'));}
  message(value){this.dispatchEvent(new MessageEvent('message',{data:value}));}
  send(value){this.sent.push(value);}
  close(){if(this.readyState===3)return;this.readyState=3;this.dispatchEvent(new Event('close'));}
}
const reply=(data,status=200,headers={})=>new Response(JSON.stringify(data),{status,headers});
const fetchImpl=async(url,options)=>options.method==='OPTIONS'?reply({},200,{'set-cookie':'AWSALBCORS=unit-affinity; Secure'}):reply({connectionToken:'unit-connection-id',availableTransports:[{transport:'WebSockets',transferFormats:['Text']}]});
async function until(check){for(let i=0;i<100;i++){if(check())return;await new Promise(r=>setTimeout(r,2));}throw Error('Mock connection did not reach expected state.');}
test('the F1 client shifts feed data, positions and connection status together for a delayed view',async()=>{
  let clock=base;const client=new F1LiveClient({tokens:{read:async()=>({value:'unit-token-not-real',expiresAt:base+3600000})},fetchImpl,WebSocketImpl:MockSocket,now:()=>clock,retryBase:1});
  try{
    await client.connect();await until(()=>MockSocket.last?.url);const socket=MockSocket.last;
    assert.equal((await client.snapshot({delayMs:30000})).connection.state,'connecting','an explicit connect shows at once');
    socket.open();socket.message('{}\x1e');socket.message(JSON.stringify({type:3,invocationId:'1',result:{Heartbeat:{Utc:utc(0)},SessionInfo:{Key:9,Name:'Race'},SessionStatus:{Status:'Started'},DriverList:{16:{Tla:'LEC',FullName:'Charles Leclerc'}},TimingData:{Lines:{16:{Position:'1',NumberOfLaps:3}}}}})+'\x1e');
    clock=base+1000;socket.message(JSON.stringify({type:1,target:'feed',arguments:['Position.z',zip(position(1000,42)),utc(1000)]})+'\x1e');
    clock=base+5000;
    const live=await client.snapshot(),delayed=await client.snapshot({delayMs:30000});
    assert.equal(live.connection.state,'streaming');assert.equal(live.cars[0].points.at(-1)[1],42);
    assert.equal(delayed.connection.state,'connecting');assert.equal(delayed.cars.length,0);assert.match(delayed.connection.message,/Holding live timing back 30 s .* starts in 25 s/);
    clock=base+30500;let shifted=await client.snapshot({delayMs:30000});assert.equal(shifted.connection.state,'streaming');assert.equal(shifted.cars[0].name_acronym,'LEC');assert.equal(shifted.cars[0].points.length,0);
    clock=base+31000;shifted=await client.snapshot({delayMs:30000});assert.equal(shifted.cars[0].points.at(-1)[1],42);
    assert.equal((await client.snapshot({delayMs:30000})).connection.state,'streaming','delayed staleness is measured on the delayed clock');
    client.disconnect();assert.equal((await client.snapshot({delayMs:30000})).connection.state,'disconnected','an explicit disconnect shows at once');
  }finally{client.disconnect();}
});

test('views validate liveDelayMs, shift the live clock and coordinates, and start a new motion epoch',async()=>{
  const now=base+60000,f=fakeLive(),seen=[];
  const delayedPoints=new Map([[16,[[base+28000,1,0,0],[base+29000,2,0,0]]]]);
  f.live.store={revision:1,points:new Map([[16,[[base+28000,1,0,0],[base+59000,9,0,0]]]])};f.live.generation=1;
  f.live.shifted=delayMs=>{seen.push(delayMs);return {state:{revision:7,points:delayedPoints},connection:{state:'streaming'}};};
  const original=f.live.snapshot;f.live.snapshot=async options=>{seen.push(options?.delayMs);const s=await original();return {...s,connection:{state:'streaming',message:'Receiving F1 live timing.'},updatedAt:now-30500};};
  const views=new ViewService({live:f.live,now:()=>now}),v=views.create({source:'live'});
  try{
    for(const bad of [-1,1.5,300001,'30000',null])assert.throws(()=>views.patch(v.id,{liveDelayMs:bad}),/liveDelayMs/);
    const before=await views.snapshot(v.id);assert.equal(before.playback.delayMs,0);assert.equal(before.playback.time,now);assert.equal(before.settings.liveDelayMs,0);
    views.patch(v.id,{liveDelayMs:30000});const after=await views.snapshot(v.id);
    assert.equal(after.playback.time,now-30000);assert.equal(after.playback.delayMs,30000);assert.equal(after.settings.liveDelayMs,30000);assert.notEqual(after.motionEpoch,before.motionEpoch);assert.match(after.message,/30 s behind live timing/);
    assert.ok(seen.includes(30000));assert.equal(views.liveRevision(v),'7/streaming');
    const packet=views.coordinates(v.id,after);assert.deepEqual(packet.cars[0].points.map(p=>p[1]),[1,2]);
    views.patch(v.id,{source:'history'});assert.equal((await views.snapshot(v.id)).playback.delayMs,0,'historical views ignore the live delay');
  }finally{views.close();}
});

test('the motion buffer measures live sample age on the delayed clock',()=>{
  let now=0;const wall=100000,buffer=new MotionBuffer({now:()=>now,wall:()=>wall,liveDelay:100});
  buffer.state({motionEpoch:'live-d',source:'live',serverTime:wall,playback:{time:wall-30000,delayMs:30000}});
  buffer.coordinates({epoch:'live-d',replace:true,from:null,until:null,latest:wall-30000,cars:[{driverNumber:2,points:[[wall-30200,10,20],[wall-30000,30,40]]}]});
  assert.equal(buffer.location(2).x,20);assert.equal(buffer.location(2).stale,false);
  const undelayed=new MotionBuffer({now:()=>now,wall:()=>wall,liveDelay:100});undelayed.state({motionEpoch:'live',source:'live',serverTime:wall,playback:{time:wall}});
  undelayed.coordinates({epoch:'live',replace:true,from:null,until:null,latest:wall-30000,cars:[{driverNumber:2,points:[[wall-30200,10,20],[wall-30000,30,40]]}]});
  assert.equal(undelayed.location(2),null,'without the delay those samples are too old to draw');
});

test('disconnect clears withheld standings, geometry, radio and events in all live views',async()=>{
  let clock=base;
  const live=new F1LiveClient({tokens:{read:async()=>({value:'fixture',expiresAt:base+3600000})},now:()=>clock});
  const views=new ViewService({live,now:()=>clock}),v=views.create({source:'live'});
  try{
    live.connection={state:'streaming',message:'On'};
    live.ingest('SessionInfo',{Key:1,Path:'fixture/'},utc(0));
    live.ingest('DriverList',{16:{Tla:'LEC'}},utc(0));
    live.ingest('TeamRadio',{Captures:{0:{Utc:utc(0),RacingNumber:16,Path:'clip.mp3'}}},utc(0));
    clock+=31000;
    views.patch(v.id,{liveDelayMs:30000});
    const before=await views.snapshot(v.id);
    await views.radio(v.id,{action:'play',clipId:before.events.items[0].clipId});
    live.ingest('TimingData',{Lines:{16:{Position:'1'}}},utc(31000));
    assert.equal((await views.snapshot(v.id)).cars[0].position,null);
    live.disconnect();
    for(const liveDelayMs of [30000,0,60000]){
      views.patch(v.id,{liveDelayMs});
      const s=await views.snapshot(v.id);
      assert.equal(s.status,'disconnected');assert.equal(s.session.key,null);
      assert.equal(s.cars.length,0);assert.equal(s.radio,null);
      assert.equal(s.geometry,null);assert.equal(s.events.total,0);
    }
  }finally{views.close();}
});

test('all open views can stream different delays without rebuilding checkpoints every tick',()=>{
  const {delay,at}=journal();
  const views=new ViewService({live:{shifted:ms=>delay.view(ms)}});
  const active=Array.from({length:views.maxViews},(_,i)=>{
    const v=views.create({source:'live'});
    return views.patch(v.id,{liveDelayMs:(i+1)*1000});
  });
  at(0);apply(delay,'Position.z',position(0,1),0);
  at(15000);
  const copies=active.map(v=>delay.view(v.liveDelayMs));
  assert.equal(new Set(copies).size,12);
  for(let tick=0;tick<100;tick++){
    at(15000+tick*50);
    for(const [i,v] of active.entries()){
      views.liveRevision(v);
      assert.equal(delay.views.get(v.liveDelayMs),copies[i]);
    }
  }
  views.patch(active[0].id,{liveDelayMs:2000});
  assert.equal(delay.view(2000),copies[1]);
  views.close();
});

test('equal-time cache accesses evict the least recently read delay and idle copies expire during trim',()=>{
  const {delay,at}=journal({maxViews:2,retainMs:10000,checkpointMs:1000,idleMs:500});
  apply(delay,'Position.z',position(0,1),0);
  const first=delay.view(2000);
  delay.view(3000);delay.view(2000);delay.view(4000);
  assert.equal(delay.views.get(2000),first);
  assert.equal(delay.views.has(3000),false);
  at(12000);apply(delay,'Position.z',position(12000,2),12000);
  assert.equal(delay.views.size,0);
});
