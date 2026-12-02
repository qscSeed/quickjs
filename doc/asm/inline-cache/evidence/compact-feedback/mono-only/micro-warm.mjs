import * as os from 'os';
const n=8000000;
function cpuWarmup(n){let v=0;for(let i=0;i<n;i++)v=(v+(i&7)+1)|0;return v;}
if(cpuWarmup(67108864)!==301989888)throw Error('fixed CPU warmup checksum');

function shapes(count){let list=[];for(let j=0;j<count;j++){let o={};for(let k=0;k<j;k++)o['p'+k]=k;o.x=1;list.push(o);}return list;}
const mono=shapes(1),poly=shapes(4),mega=shapes(16),proto=[Object.create({x:1})];
const regexp=[/x/];
const methodFn=function(){return 1;},proto_method=[Object.create({f:methodFn})],own_method=[{f:methodFn}];
const cases=[['mono',mono,'return o.x'],['poly',poly,'return o.x'],['mega',mega,'return o.x'],['keyed',mono,'return o[k]'],['prototype',proto,'return o.x'],['proto_method',proto_method,'return o.f()'],['own_method',own_method,'return o.f()'],['builtin_method',regexp,'return typeof o.exec === \"function\" ? 1 : 0'],['store',mono,'o.x=v;return v'],['keyed_store',mono,'o[k]=v;return v'],['empty_call',mono,'return 1'],['constant',mono,'return 1+0.125']];
for(const [kind,objects,body] of cases){
 const fn=new Function('o','k','v',body),mask=objects.length-1;
 function run(count){let sum=0;for(let i=0;i<count;i++)sum+=fn(objects[i&mask],'x',1);return sum;}
 run(100000);const start=os.now(),sum=run(n),ms=os.now()-start,expected=n*(kind==='constant'?1.125:1);
 if(sum!==expected)throw Error('prototype data micro mismatch '+kind);
 print(JSON.stringify({kind,iterations:n,ms,ns_per_iteration:ms*1000000/n,checksum:sum}));
}
