/* Fixed work for state-root loads, closure cells, rest and constructor checks. */
'use strict';
const name=scriptArgs[1], n=+scriptArgs[2];
function ordinary(a) { return a+1|0; }
function reader(a) { return () => a; }
function writer() { let a=0; return v => (a=v); }
const get=reader(7), set=writer();
function rest(a,...values) { return values.length+a; }
class Base { constructor(a) { this.a=a; } }
class Derived extends Base { constructor(a) { super(a); } }
let checksum=0;
const begin=Date.now();
switch(name) {
case 'local': for(let i=0;i<n;i++) checksum^=ordinary(i); break;
case 'closure_read': for(let i=0;i<n;i++) checksum^=get(); break;
case 'closure_write': for(let i=0;i<n;i++) checksum^=set(i); break;
case 'rest': for(let i=0;i<n;i++) checksum^=rest(i,1,2); break;
case 'constructor': for(let i=0;i<n;i++) checksum^=(new Derived(i)).a; break;
default: throw Error(name);
}
print(JSON.stringify({name,n,checksum,wall_ms:Date.now()-begin}));
