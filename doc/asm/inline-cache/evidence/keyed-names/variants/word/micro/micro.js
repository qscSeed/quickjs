"use strict";
function load(o,k,n){let s=0;for(let i=0;i<n;i++)s=(s+o[k])|0;return s;}
function store(o,k,n){for(let i=0;i<n;i++)o[k]=i;return o[k];}
function multi(o,keys,n){let s=0;for(let i=0;i<n;i++)s=(s+o[keys[i&(keys.length-1)]])|0;return s;}
function named(o,k,n){let s=0;for(let i=0;i<n;i++)s=(s+o.value)|0;return s;}
function callee(i){return (i+1)|0;}
function calls(o,k,n){let s=0;for(let i=0;i<n;i++)s=(s+callee(i))|0;return s;}
function fresh(o,k,n){let s=0;for(let i=0;i<n;i++)s=(s+o['dynamic'+(i&3)])|0;return s;}
const n=16777216,symbol=Symbol('key'),globalSymbol=Symbol.for('global-key');
const own={value:7,0:7,7:7,[symbol]:7,[globalSymbol]:7},proto=Object.create({value:7}),getter={get value(){return 7;}};
const dynamic={},keys=[];for(let i=0;i<8;i++){const k='dynamic'+i;keys.push(k);dynamic[k]=7;}
const cases=[['keyedOwn',load,own,'value'],['keyedPrototype',load,proto,'value'],['keyedGetter',load,getter,'value'],['symbol',load,own,symbol],['globalSymbol',load,own,globalSymbol],['integerObject',load,own,7],['polyKey',multi,dynamic,keys.slice(0,4)],['megaKey',multi,dynamic,keys],['freshKey',fresh,dynamic,null],['keyedStore',store,{value:0},'value'],['denseControl',load,[7,7],0],['typedControl',load,new Uint8Array([7]),0],['namedControl',named,own,null],['callsControl',calls,null,null]];
if(load(own,'value',n*4)!==(n*4*7|0))throw Error('warmup');
for(const [name,fn,o,k] of cases){fn(o,k,4096);const start=performance.now(),sum=fn(o,k,n),ms=performance.now()-start;const expected=name==='callsControl'?(n/2*(n+1)|0):name==='keyedStore'?n-1:(n*7|0);if(sum!==expected)throw Error(name+' '+sum+' '+expected);print(JSON.stringify({name,n,ms,checksum:sum}));}
