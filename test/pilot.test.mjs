import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as T from 'three';
import {carGeometry} from '../public/car-model.js';
import {monzaRace,pilotTeam,panels} from '../public/livery.js';

test('Monza artwork requires the race, team and driver to match',()=>{
  const session={key:9590,circuit:'Monza'};
  assert.ok(monzaRace({source:'history',session}));
  assert.ok(!monzaRace({source:'live',session}));
  assert.ok(!monzaRace({source:'history',session:{...session,key:9591}}));
  for(const driverNumber of [16,55])assert.equal(pilotTeam({teamName:'Ferrari',driverNumber}),'ferrari');
  for(const driverNumber of [4,81])assert.equal(pilotTeam({teamName:'McLaren',driverNumber}),'mclaren');
  assert.equal(pilotTeam({teamName:'McLaren',driverNumber:16}),null);
  assert.equal(pilotTeam({teamName:'Ferrari',driverNumber:44}),null);
});

test('decal panels fit the atlas without overlaps',()=>{
  const regions=Object.values(panels);
  for(const [i,[x,y,w,h]] of regions.entries()){
    assert.ok(x>=0 && y>=0 && x+w<=2048 && y+h<=1024);
    for(const [a,b,c,d] of regions.slice(0,i))assert.ok(x+w<=a||a+c<=x||y+h<=b||b+d<=y);
  }
});

test('both close-up cars fit the ghosting footprint, rest on the road and render in one batch',()=>{
  for(const team of ['ferrari','mclaren']){
    const g=carGeometry(T,team);
    g.computeBoundingBox();
    const {min,max}=g.boundingBox;
    assert.ok(min.x>=-2.8&&max.x<=2.8&&min.z>=-1&&max.z<=1);
    assert.equal(min.y,0);assert.ok(max.y>1&&max.y<1.3);
    for(const attr of Object.values(g.attributes)){
      assert.equal(attr.count,g.attributes.position.count);assert.ok(attr.array.every(Number.isFinite));
    }
    assert.ok(g.attributes.uv.array.every(n=>n>=0&&n<=1));
    assert.ok(g.index.array.every(n=>n<g.attributes.position.count));
    assert.ok(g.index.count<60000);assert.equal(g.groups.length,0);
    g.dispose();
  }
});
