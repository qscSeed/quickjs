/* Owned cached receivers/keys, slow getters and final-release transitions. */
'use strict';
let checks = 0;
function same(actual, expected) {
    checks++;
    if (!Object.is(actual, expected)) throw Error('got '+actual+', expected '+expected);
}
function field(o) { return o.child.leaf + 1; }
function missing(o) { return o.absent; }
function length(o) { return o.length + 1; }
function method(o) { return o.method(4); }
function indexed(o, k) { return o[k]; }
function indexedMethod(o, k) { return o[k](4); }
same(field({child:{leaf:7}}), 8);
same(field(Object.create({child:{leaf:9}})), 10);
same(missing({}), undefined);
same(missing(Object.create(null)), undefined);
same(length('abc'), 4);
same(length([1,2]), 3);
let lengthGets=0;
same(length({get length(){lengthGets++;return 2}}),3);same(lengthGets,1);
same(missing(1n),undefined);
same(method({n:5,method(x){return this.n+x}}), 9);
let gets = 0;
const fresh = {get child(){gets++;return {leaf:11}}};
for (let i=0;i<20;i++) same(field(fresh), 12);
same(gets, 20);
// Each intermediate returned by the getter is owned only by this expression.
function deep(o) { return o.child.next.leaf; }
same(deep({get child(){return {next:{leaf:17}}}}), 17);
same(method({get method(){return function(x){return this.n+x}},n:8}), 12);
function freshMethod(o) { return o.child.method(); }
same(freshMethod({get child(){return {n:19,method(){return this.n}}}}), 19);
let receiver;
const inherited = Object.create({get child(){receiver=this;return {leaf:23}}});
same(field(inherited), 24);
same(receiver, inherited);
let traps = 0;
same(field(new Proxy({child:{leaf:29}}, {get(t,k,r){traps++;return Reflect.get(t,k,r)}})), 30);
same(traps, 1);
let threw = 0;
try { field({get child(){throw new Error('cached getter')}}); }
catch(e) { same(e.message, 'cached getter'); threw++; }
try { field(null); } catch(e) { same(e instanceof TypeError, true); threw++; }
same(threw, 2);
const array = [3,5,7];
same(indexed(array,1), 5);
same(indexed(array,'1'), 5);
same(indexed(array,-1), undefined);
array[-1]=13; array[1.5]=31;
same(indexed(array,-1), 13);
same(indexed(array,1.5), 31);
same(indexed(array,100), undefined);
let conversions = 0;
same(indexed(array,{toString(){conversions++;return '0'}}), 3);
same(conversions, 1);
let keyThrows=0;
try {indexed(array,{toString(){keyThrows++;throw Error('cached key')}});}
catch(e){same(e.message,'cached key');}
same(keyThrows,1);
const symbol = Symbol('key'); array[symbol]=37;
same(indexed(array,symbol), 37);
same(indexed(new Uint8Array([41]),0), 41);
let arrayGets=0;
const accessor=[0];Object.defineProperty(accessor,'0',{get(){arrayGets++;return 43}});
same(indexed(accessor,0), 43);same(arrayGets,1);
const hole=[1,,3];Object.setPrototypeOf(hole,{1:47});
same(indexed(hole,1),47);
const methods=[function(x){return this.n+x}];methods.n=49;
same(indexedMethod(methods,0),53);
// Final-release of the fresh array and element must retain the cached result.
function freshArray(o){return o.child[0].leaf;}
for(let i=0;i<20;i++) same(freshArray({get child(){return [{leaf:59}]}}),59);
same(field({child:{leaf:61}}),62);
print('asm cached properties: '+checks+' checks passed');
