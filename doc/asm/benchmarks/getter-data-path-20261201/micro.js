'use strict';
function loop(a,n){let s=0;for(let i=0;i<n;i++)s=(s+a.length)|0;return s;}
function field(a,n){let s=0;for(let i=0;i<n;i++)s=(s+a.value)|0;return s;}
const n=2097152;
const receiver={n:7,get value(){return this.n}};
const proto={get value(){return this.n}};
const inherited=Object.create(proto);inherited.n=7;
const map=new Map([[1,2]]);Object.defineProperty(map,'value',Object.getOwnPropertyDescriptor(Map.prototype,'size'));
const cases=[['taLength',loop,new Uint8Array(7),7],['arrayLength',loop,new Array(7),7],['ownGetter',field,receiver,7],['protoGetter',field,inherited,7],['CGetter',field,map,1],['dataField',field,{value:7},7]];
for(const [name,run,o,v] of cases){run(o,4096);const start=performance.now();const crc=run(o,n);const ms=performance.now()-start;if(crc!==(n*v|0))throw Error('checksum '+name);print(JSON.stringify({name,n,ms,crc}));}
