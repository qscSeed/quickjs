"use strict";
function literal(o,p,n){let s=0;for(let i=0;i<n;i++)s=(s+o['dynamic'+(i&3)])|0;return s;}
function dynamic(o,p,n){let s=0;for(let i=0;i<n;i++)s=(s+o[p+(i&3)])|0;return s;}
function canonical(o,p,n){let s=0;for(let i=0;i<n;i++)s=(s+o[p])|0;return s;}
function callee(i){return(i+1)|0;}function calls(o,p,n){let s=0;for(let i=0;i<n;i++)s=(s+callee(i))|0;return s;}
const cases=[['literal8',literal,'dynamic',4194304],['ascii8',dynamic,'a'.repeat(7),4194304],['ascii16',dynamic,'a'.repeat(15),1048576],['ascii32',dynamic,'a'.repeat(31),1048576],['ascii64',dynamic,'a'.repeat(63),1048576],['wide8',dynamic,'中'.repeat(7),4194304],['wide32',dynamic,'中'.repeat(31),1048576],['canonical',canonical,'value',16777216],['calls',calls,'',16777216]];
for(const [name,fn,p,n]of cases){const o={value:7};for(let i=0;i<4;i++)o[p+i]=7;fn(o,p,8192);const start=performance.now(),checksum=fn(o,p,n),ms=performance.now()-start;const expected=name==='calls'?(n/2*(n+1)|0):n*7|0;if(checksum!==expected)throw Error(name+' '+checksum+' '+expected);print(JSON.stringify({name,n,ms,checksum}));}
