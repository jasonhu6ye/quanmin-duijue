import fs from 'fs';import * as T from 'three';import {FBXLoader} from 'three/examples/jsm/loaders/FBXLoader.js';
globalThis.window=globalThis;globalThis.document={createElementNS:()=>({addEventListener(){},removeEventListener(){}})};
const J=['pelvis','spine_02','spine_03','neck_01','Head',...['l','r'].flatMap(s=>['upperarm_','lowerarm_','hand_','middle_01_','thigh_','calf_','foot_','ball_'].map(b=>b+s))];
const out={};
for(const [f,tag] of [['/tmp/ual1.fbx',''],['/tmp/ual2.fbx','']]){const b=fs.readFileSync(f),o=new FBXLoader().parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'');
 const bones={};o.traverse(n=>{if(!bones[n.name])bones[n.name]=n});
 if(process.argv[2]==='ls'){console.log(f,Object.keys(bones).join(' '));console.log(o.animations.map(a=>a.name+':'+a.duration.toFixed(2)).join(' '));continue}
 const mx=new T.AnimationMixer(o);for(const a of o.animations){const nm=a.name.replace(/^.*\|/,'');mx.stopAllAction();const ac=mx.clipAction(a);ac.setLoop(T.LoopOnce);ac.clampWhenFinished=true;ac.play();const n=Math.round(a.duration*30),F=[];
  for(let i=0;i<=n;i++){mx.setTime(Math.min(a.duration-1e-4,i/30));o.updateMatrixWorld(true);const v=k=>bones[k].getWorldPosition(new T.Vector3());const P=J.map(v);
   const ax=(k,x,y,z)=>new T.Vector3(x,y,z).transformDirection(bones[k].matrixWorld);P[4].addScaledVector(ax('Head',0,1,0),globalThis.U*.11);
   for(const [q,s] of [[12,'l'],[20,'r']])P[q].addScaledVector(ax('ball_'+s,0,1,0),globalThis.U*.07);
   for(const s of 'rl')P.push(v('index_01_'+s).sub(v('pinky_01_'+s)).normalize().multiplyScalar(globalThis.U));
   F.push(P.map(p=>[p.x,p.y,p.z].map(c=>+(c/U).toFixed(3))))}out[nm]=F}}
if(process.argv[2]!=='ls'){fs.writeFileSync('raw2.json',JSON.stringify(out));for(const k in out)console.log(k,out[k].length)}
