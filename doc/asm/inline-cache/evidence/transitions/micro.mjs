import * as os from 'os';
const n=1500000;
function named(i){let o={};o.a=i;o.b=i+1;o.c=i+2;return o;}
function keyed(i,a,b,c){let o={};o[a]=i;o[b]=i+1;o[c]=i+2;return o;}
function own(o,i){o.a=i;o.b=i+1;o.c=i+2;return o.c;}
for(const kind of ['named','keyed','own']){
 let sum=0,o={a:0,b:0,c:0};
 function run(count){let s=0;if(kind==='named'){for(let i=0;i<count;i++)s+=named(i).c;}
 else if(kind==='keyed'){for(let i=0;i<count;i++)s+=keyed(i,'a','b','c').c;}
 else{for(let i=0;i<count;i++)s+=own(o,i);}return s;}
 run(100000);const start=os.now();sum=run(n);const ms=os.now()-start;
 if(sum!==n*(n-1)/2+2*n)throw Error('micro mismatch');
 print(JSON.stringify({kind,iterations:n,ms,ns_per_iteration:ms*1000000/n,checksum:sum}));
}
