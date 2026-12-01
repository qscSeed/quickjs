"use strict";
function own(o,n){let s=0;for(let i=0;i<n;i++)s=(s+o.value)|0;return s;}
function put(o,n){let s=0;for(let i=0;i<n;i++){o.value=i;s=(s+o.value)|0;}return s;}
function len(o,n){let s=0;for(let i=0;i<n;i++)s=(s+o.length)|0;return s;}
function poly(objects,n){let s=0;for(let i=0;i<n;i++)s=(s+objects[i&3].value)|0;return s;}
function mega(objects,n){let s=0;for(let i=0;i<n;i++)s=(s+objects[i&7].value)|0;return s;}
const shapes=[];for(let j=0;j<8;j++){let o={};for(let k=0;k<j;k++)o['prefix'+k]=k;o.value=7;shapes.push(o);}
const n=16777216, inherited=Object.create({value:7});
const cases=[["own",own,{value:7},n*7|0],["prototype",own,inherited,n*7|0],["store",put,{value:0},(n/2*(n-1))|0],["arrayLength",len,new Array(7),n*7|0],["taLength",len,new Uint8Array(7),n*7|0],["poly",poly,shapes.slice(0,4),n*7|0],["mega",mega,shapes,n*7|0]];
if(own({value:7},n*16)!==((n*16*7)|0))throw Error('warmup checksum');
for(const [name,fn,object,expected] of cases){fn(object,4096);const begin=performance.now();const checksum=fn(object,n);const ms=performance.now()-begin;if(checksum!==expected)throw Error(name+" "+checksum+" "+expected);print(JSON.stringify({name,n,ms,checksum}));}
