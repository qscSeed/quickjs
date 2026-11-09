/* Differential transcript for generated handlers. Run unchanged on the frozen
 * C/ASM baseline and both generated stack modes; compare the complete output.
 * Functions and argument arrays prevent constant folding of the tested ops. */
'use strict';
let checksum = 2166136261, cases = 0;
function record(value) {
    let text = typeof value + ':' + (Object.is(value, -0) ? '-0' : String(value));
    for (let i = 0; i < text.length; i++) checksum = Math.imul(checksum ^ text.charCodeAt(i), 16777619);
    cases++;
}
function capture(fn, ...args) {
    try { record(fn(...args)); } catch (e) { record('error:' + e.name); }
}
const values = [0, -0, 1, -1, 2, -2, 31, 32, 33, -33, 2147483647,
    -2147483648, 2147483648, 4294967295, .5, -1.5, Infinity, -Infinity,
    NaN, true, false, null, undefined, '', '2', 'bad', 0n, 2n, Symbol('s')];
const binary = [(a,b)=>a+b,(a,b)=>a-b,(a,b)=>a*b,(a,b)=>a/b,(a,b)=>a%b,
    (a,b)=>a&b,(a,b)=>a|b,(a,b)=>a^b,(a,b)=>a<<b,(a,b)=>a>>b,(a,b)=>a>>>b,
    (a,b)=>a<b,(a,b)=>a<=b,(a,b)=>a>b,(a,b)=>a>=b,(a,b)=>a==b,(a,b)=>a!=b,
    (a,b)=>a===b,(a,b)=>a!==b];
for (const op of binary) for (const a of values) for (const b of values) capture(op,a,b);
for (const a of values) {
    for (const op of [a=>-a,a=>+a,a=>~a,a=>++a,a=>--a]) capture(op,a);
    capture((a,b)=>a**b, a, 0);
}
// Shape hash chains, prototype traversal, accessors, proxies and string length.
function get(o) { return o.target; }
function method(o) { return o.target(); }
const root = {target: 73};
let object = Object.create(root);
for (let i = 0; i < 1000; i++) object['field' + i] = i;
for (let i = 0; i < 100; i++) {
    record(get(object));
    object.target = 'own' + i;
    record(get(object));
    delete object.target;
}
record(get(Object.create(null)));
const getter = {get target() { return this.receiver; }};
record(get(Object.assign(Object.create(getter), {receiver: 'accessor-this'})));
const proxy = new Proxy({target: 91}, {get(t,k,r) { return Reflect.get(t,k,r); }});
record(get(Object.create(proxy)));
record(method({receiver: 'method-this',target() {return this.receiver;}}));
for (const value of ['', 'abc', '\u4e2d\ud83d\ude00', 'a'.repeat(1024)]) record(value.length);
// Cold coercion must retain left-to-right order and original owned operands.
let order = [];
function a() { return {valueOf() { order.push('a'); return 7; }}; }
function b() { return {valueOf() { order.push('b'); return 2; }}; }
for (const op of binary) { order=[]; capture(op,a(),b()); record(order.join(',')); }
if (cases !== 16399 || (checksum >>> 0) !== 3225258874)
    throw Error('generated-handler transcript differs from frozen baseline: '+cases+'/'+(checksum>>>0));
print('codegen differential: cases='+cases+' checksum='+(checksum>>>0));
