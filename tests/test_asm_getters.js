/* Descriptor-selected accessors must preserve receiver, owners and exceptions. */
'use strict';
let checks=0;
function same(a,b){checks++;if(!Object.is(a,b))throw Error('got '+a+', expected '+b);}
function throws(f){let ok=false;try{f()}catch(e){ok=e instanceof TypeError}same(ok,true);}
function length(o){return o.length;}
const types=[Uint8ClampedArray,Int8Array,Uint8Array,Int16Array,Uint16Array,Int32Array,Uint32Array,Float32Array,Float64Array,BigInt64Array,BigUint64Array];
if(typeof Float16Array!=='undefined')types.push(Float16Array);
for(const T of types){
    const a=new T(7);same(length(a),7);
    Object.defineProperty(a,'length',{value:41,configurable:true});same(length(a),41);
    delete a.length;same(length(a),7);
    let got;
    Object.defineProperty(a,'length',{get(){got=this;return 43},configurable:true});
    same(length(a),43);same(got,a);delete a.length;
    const old=Object.getPrototypeOf(a);
    Object.setPrototypeOf(a,{length:47});same(length(a),47);
    let proto={get length(){got=this;return 53}};
    Object.setPrototypeOf(a,proto);same(length(a),53);same(got,a);
    Object.setPrototypeOf(a,null);same(length(a),undefined);
    Object.setPrototypeOf(a,old);same(length(a),7);
}
const proto=Object.getPrototypeOf(Uint8Array.prototype);
const desc=Object.getOwnPropertyDescriptor(proto,'length');
const a=new Uint8Array(11);let got;
Object.defineProperty(proto,'length',{get(){got=this;return 59},configurable:true});
same(length(a),59);same(got,a);
Object.defineProperty(proto,'length',desc);same(length(a),11);
// Moving the intrinsic getter is valid; its actual identity is what matters.
const moved={};Object.defineProperty(moved,'length',desc);
Object.setPrototypeOf(a,moved);same(length(a),11);
throws(()=>length(Object.create(moved)));
Object.setPrototypeOf(a,Uint8Array.prototype);
throws(()=>length(new Proxy(a,{})));
let traps=0;
Object.setPrototypeOf(a,new Proxy({}, {get(t,k,r){traps++;same(r,a);return 61}}));
same(length(a),61);same(traps,1);
Object.setPrototypeOf(a,Uint8Array.prototype);
class Sub extends Uint8Array{}same(length(new Sub(13)),13);
const rab=new ArrayBuffer(16,{maxByteLength:32});
const tracking=new Uint16Array(rab),fixed=new Uint16Array(rab,8,4);
same(length(tracking),8);same(length(fixed),4);
rab.resize(24);same(length(tracking),12);same(length(fixed),4);
rab.resize(4);same(length(tracking),2);same(length(fixed),0);
rab.resize(16);same(length(fixed),4);
const detached=new Uint8Array(9);detached.buffer.transfer();same(length(detached),0);
function read(o){return o.value;}
function call(o){return o.method(3);}
let calls=0;
const base={get value(){calls++;return this.n}};
const inherited=Object.create(base);inherited.n=67;
for(let i=0;i<64;i++)same(read(inherited),67);
same(calls,64);
same(call({n:71,get method(){return function(x){return this.n+x}}}),74);
const deleted={get value(){delete this.value;return {n:73}}};
same(read(deleted).n,73);same(read(deleted),undefined);
const marker={};const failing={get value(){delete this.value;throw marker}};
try{read(failing);same(false,true)}catch(e){same(e,marker)}
same(read(failing),undefined);
const noGetter={};Object.defineProperty(noGetter,'value',{set(v){}});same(read(noGetter),undefined);
const padded={n:79};Object.defineProperty(padded,'value',{get:function(a,b,c){same(a,undefined);same(b,undefined);same(c,undefined);return this.n}});same(read(padded),79);
const bound={};Object.defineProperty(bound,'value',{get:function(){return this.n}.bind({n:83})});same(read(bound),83);
let seen;
const proxied={n:89};Object.defineProperty(proxied,'value',{get:new Proxy(function(){return this.n},{apply(f,t,args){same(args.length,0);seen=t;return Reflect.apply(f,t,args)}})});
same(read(proxied),89);same(seen,proxied);
const generated={};Object.defineProperty(generated,'value',{get:function*(){yield this.n}});generated.n=97;same(read(generated).next().value,97);
const asynchronous={};Object.defineProperty(asynchronous,'value',{get:async function(){return this.n}});same(read(asynchronous) instanceof Promise,true);
const native={};Object.defineProperty(native,'value',{get:Math.abs});same(Number.isNaN(read(native)),true);
same(read({get value(){return this}}).value instanceof Object,true);
Object.defineProperty(String.prototype,'__getter_test',{configurable:true,get(){'use strict';seen=this;return 101}});
same('abc'.__getter_test,101);same(seen,'abc');delete String.prototype.__getter_test;
Object.defineProperty(Array.prototype,'__getter_test',{configurable:true,get(){seen=this;return this.length+103}});
const arr=[1,2];same(arr.__getter_test,105);same(seen,arr);delete Array.prototype.__getter_test;
const sizeGetter=Object.getOwnPropertyDescriptor(Map.prototype,'size').get;
const map=new Map([[1,2]]);Object.defineProperty(map,'value',{get:sizeGetter});same(read(map),1);
print('asm getters: '+checks+' checks passed');
