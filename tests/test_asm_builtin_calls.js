// Leaf calls and their generic fallbacks must agree in both storage ABIs.
"use strict";
let checks = 0;
function same(actual, expected) {
    ++checks;
    if (!Object.is(actual, expected))
        throw Error("builtin call " + checks + " got " + actual + ", expected " + expected);
}
function throws(f, constructor) {
    try { f(); } catch (e) { same(e instanceof constructor, true); return; }
    throw Error("expected " + constructor.name);
}
const imul = Math.imul, sqrt = Math.sqrt, chars = String.prototype.charCodeAt;
for (const [x, y, expected] of [[-1, 2, -2], [65536, 65536, 0], [2147483647, 2, -2],
                               [0x80000000, -1, -2147483648], [3.9, 4, 12]]) {
    same(imul(x, y), expected);
    same(({ f: imul }).f(x, y), expected);
}
for (const [n, result] of [[0, 0], [-0, -0], [-1, NaN], [NaN, NaN], [Infinity, Infinity],
                           [2.25, 1.5], [2147483648 ** 2, 2147483648], [16, 4]])
    same(sqrt(n), result);
same(sqrt("81"), 9);
same(sqrt(), NaN);
same(imul(3), 0);
let effects = [];
same(imul({valueOf() {effects.push(1); return 5}}, {valueOf() {effects.push(2); return 7}}), 35);
same(effects.join(""), "12");
throws(() => sqrt(Symbol()), TypeError);
same("à".charCodeAt(0), 224);
same("A𐀀中".charCodeAt(1), 0xd800);
same("A𐀀中".charCodeAt(2), 0xdc00);
same("A𐀀中".charCodeAt(3), 0x4e2d);
same("".charCodeAt(0), NaN);
same("abc".charCodeAt(-1), NaN);
same("abc".charCodeAt(99), NaN);
same("abc".charCodeAt(1.7), 98);
same("abc".charCodeAt(), 97);
same(chars.call({toString() { return "X" }}, 0), 88);
throws(() => chars(0), TypeError);
const obj = {}, arr = [];
for (let i = 0; i < 128; i++) same(arr.push(obj), i + 1);
same(arr.push(arr), 129);
same(arr.pop(), arr);
same(arr.pop(), obj);
same(arr.push(1, 2), 129);
arr.length = 140;
same(arr.push(3), 141);
same(arr[140], 3);
const sealed = Object.seal([1]);
throws(() => sealed.push(2), TypeError);
Object.defineProperty(arr, 'length', {writable:false});
throws(() => arr.push(4), TypeError);
let seen = 0;
const proto = Object.create(Array.prototype);
Object.defineProperty(proto, '0', {set(v) {seen = v}});
const intercepted = Object.setPrototypeOf([], proto);
same(intercepted.push(91), 1);
same(seen, 91);
same(Object.hasOwn(intercepted, '0'), false);
const push = Array.prototype.push;
same(push.call({length: 3}, 4), 4);
throws(() => push(4), TypeError);
const named = { sqrt: () => 40, push: () => 41, charCodeAt: () => 42, imul: () => 43 };
same(named.sqrt(1) + named.push(1) + named.charCodeAt(0) + named.imul(1, 2), 166);
Math.sqrt = n => n + 1;
try { same(Math.sqrt(9), 10); same(sqrt(9), 3); }
finally { Math.sqrt = sqrt; }
same(new Proxy(imul, {apply() {return 51}})(3, 4), 51);
same(imul.bind(null, 3)(4), 12);
function applyOne(f, value) { return f(value); }
for (const [f, x, result] of [[sqrt, 64, 8], [Math.abs, -7, 7], [x => x + 2, 8, 10],
                               [new Proxy(sqrt, {apply() { return 11 }}), 9, 11],
                               [sqrt.bind(null), 144, 12], [sqrt, "169", 13]])
    same(applyOne(f, x), result);
throws(() => applyOne(0, 4), TypeError);
throws(() => applyOne({}, 4), TypeError);
print("asm builtin calls: " + checks + " checks");
