let o={a:1,b:2},p={inherited:3,get value(){return this.a+4;}},v=Object.create(p);v.a=5;
let a=[1,2,3],t=new Uint8Array(3),keys=['a','b'];let sum=0;
function read(o,k){return o[k];}function write(o,k,v){o[k]=v;}function method(o,k){return o[k]();}function compound(o,k){return o[k]+=1;}
let m={a:0,f(){return 7;}};
for(let i=0;i<20000;i++){sum+=read(o,keys[i&1])+read(v,'inherited')+read(v,'value');write(o,'a',1);compound(m,'a');sum+=method(m,'f');a[i%3]=i;t[i%3]=i;}
let d={};for(let j=0;j<4;j++)d['dynamic'+j]=7;for(let i=0;i<20000;i++){if(read(d,'dynamic'+(i&3))!==7)throw Error('fresh key');}
function create(v,k){let o={};o.x=v;o[k]=v+1;o.z={value:v};return o;}
for(let i=0;i<4000;i++){let q=create(i,'y');if(q.x!==i||q.y!==i+1||q.z.value!==i)throw Error('transition');}
if(sum!==410000||m.a!==20000)throw Error('profile semantic mismatch '+sum);
