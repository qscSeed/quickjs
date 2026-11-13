/* Fixed-work diagnostics: ordinary calls avoid per-iteration heap allocation. */
'use strict';
const name = scriptArgs[1];
const n = +scriptArgs[2];
function f0() { return 7; }
function f1(a) { return (a + 1) | 0; }
function f2(a,b) { return (a+b)|0; }
function f3(a,b,c) { return (a+b+c)|0; }
function missing(a, b, c) { return a; }
function locals(a) {
    let b=a+1,c=a+2,d=a+3,e=a+4,f=a+5,g=a+6,h=a+7,j=a+8;
    return b^c^d^e^f^g^h^j;
}
const receiver = { f(a,b,c) { return a^b^c; } };
function Box(a) { this.x=a; }
let checksum=0;
const begin=Date.now();
switch (name) {
case 'loop': for(let i=0;i<n;i++) checksum^=(i+1); break;
case 'call0': for(let i=0;i<n;i++) checksum^=f0(); break;
case 'call1': for(let i=0;i<n;i++) checksum^=f1(i); break;
case 'call2': for(let i=0;i<n;i++) checksum^=f2(i,1); break;
case 'call3': for(let i=0;i<n;i++) checksum^=f3(i,1,2); break;
case 'method3': for(let i=0;i<n;i++) checksum^=receiver.f(i,1,2); break;
case 'missing': for(let i=0;i<n;i++) checksum^=missing(i); break;
case 'locals8': for(let i=0;i<n;i++) checksum^=locals(i); break;
case 'constructor': for(let i=0;i<n;i++) checksum^=(new Box(i)).x; break;
case 'constant': for(let i=0;i<n;i++) checksum+=1.25; break;
default: throw Error('unknown case '+name);
}
print(JSON.stringify({name,n,checksum,wall_ms:Date.now()-begin}));
