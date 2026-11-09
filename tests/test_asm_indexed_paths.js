var checks = 0;
function check(ok) { checks++; if (!ok) throw Error('indexed check ' + checks); }
var constructors = [Uint8ClampedArray, Int8Array, Uint8Array, Int16Array,
                    Uint16Array, Int32Array, Uint32Array, Float32Array, Float64Array];
function read(a, i) { return a[i]; }
for (var Type of constructors) {
    var a = new Type([1, 2, 3]);
    check(read(a, 0) === 1 && read(a, 2) === 3);
    check(read(a, -1) === undefined && read(a, 3) === undefined);
    check(read(a, '1') === 2 && read(a, -0) === 1);
    var order = '';
    check(read(a, { [Symbol.toPrimitive](hint) { order += hint; return 1; } }) === 2);
    check(order === 'string');
    a[1] += 4;
    check(a[1] === 6);
    check((new Type([11]))[0] === 11);
    check(read(a.subarray(1), 0) === 6);
    try { a[0](); check(false); } catch (e) { check(e instanceof TypeError); }
    a.extra = 13;
    check(a.extra === 13);
}
for (var Type of [BigInt64Array, BigUint64Array]) {
    var b = new Type([1n, 2n]);
    check(b[0] === 1n && b[1] === 2n && b[-1] === undefined);
    b[1] += 3n;
    check(b[1] === 5n);
}
if (typeof Float16Array === 'function') {
    var half = new Float16Array([-0, 1.5, Infinity]);
    check(Object.is(half[0], -0) && half[1] === 1.5 && half[2] === Infinity);
}
var proxyReads = 0;
var wrapped = new Proxy(new Uint8Array([7]), {
    get(target, key) { proxyReads++; return target[key]; }
});
check(wrapped[0] === 7 && proxyReads === 1);
var marker = {};
try { read(new Uint8Array(1), { toString() { throw marker; } }); check(false); }
catch (e) { check(e === marker); }
for (var text of ['', 'abc', '中文𐐀', 'x'.repeat(100) + 'y'.repeat(100)]) {
    check(text.length === Array.from(text).reduce((n, c) => n + c.length, 0));
    check(text['length'] === text.length);
    check(({ value: text }).value.length === text.length);
    check((text + 'z').length === text.length + 1);
    check(new String(text).length === text.length);
}
var receiver;
Object.defineProperty(String.prototype, 'readReceiver', {
    get() { 'use strict'; receiver = this; return this.length; }, configurable: true
});
check('abc'.readReceiver === 3 && receiver === 'abc');
delete String.prototype.readReceiver;
check(new String('abc').length === 3);
function store(a, key, value) { a[key] = value; }
for (var value of [0, -1, 1.5, -0, NaN, {}, Symbol('slot'), 1n << 100n]) {
    var dense = [value];
    store(dense, 0, value);
    check(Object.is(dense[0], value));
    store(dense, 0, 17);
    check(dense[0] === 17);
    store(dense, 0, value);
    check(Object.is(dense[0], value));
}
var append = [];
store(append, 0, 19);
check(append.length === 1 && append[0] === 19);
store(append, 2, 23);
check(append.length === 3 && !(1 in append) && append[2] === 23);
var writable = [1], stores = 0;
Object.defineProperty(writable, '0', { set(value) { stores += value; } });
store(writable, 0, 3);
check(stores === 3);
var immutable = Object.freeze([29]);
try { (function() { 'use strict'; immutable[0] = 31; })(); check(false); }
catch (e) { check(e instanceof TypeError && immutable[0] === 29); }
var keyOrder = '';
store(append, { toString() { keyOrder += 'key'; return '0'; } }, 37);
check(keyOrder === 'key' && append[0] === 37);
var receiver = new Proxy([0], { set(target, key, value) { stores++; target[key] = value; return true; } });
store(receiver, 0, 41);
check(receiver[0] === 41 && stores === 4);
print('asm indexed paths: ' + checks + ' checks passed');
