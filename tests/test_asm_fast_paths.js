/* Native fast-path guards and ownership semantics; also run with pristine C. */
"use strict";
let checks = 0;
function equal(actual, expected) {
    checks++;
    if (!Object.is(actual, expected))
        throw Error("got " + String(actual) + ", expected " + String(expected));
}
function throws(fn) {
    checks++;
    try { fn(); } catch (e) {
        if (e instanceof TypeError) return;
        throw e;
    }
    throw Error("expected TypeError");
}

const wide = {};
for (let i = 0; i < 500; i++) wide["p" + i] = {i};
equal(wide.p0.i, 0);
equal(wide.p17.i, 17);
equal(wide.p131.i, 131);
equal(wide.p499.i, 499);
delete wide.p131;
equal(wide.p131, undefined);
wide.p131 = {i: 900};
equal(wide.p131.i, 900);
wide.p131 = wide.p131;
equal(wide.p131.i, 900);
let proto = {answer: 42};
for (let i = 0; i < 30; i++) proto = Object.create(proto);
const child = Object.create(proto);
equal(child.answer, 42);
equal(child.absent, undefined);
child.answer = 7;
equal(child.answer, 7);
equal(proto.answer, 42);

let receiver, reads = 0, writes = 0;
const accessors = {
    get field() { reads++; receiver = this; return this.value; },
    set field(v) { writes++; receiver = this; this.value = v; }
};
const derived = Object.create(accessors);
derived.value = 11;
equal(derived.field, 11);
equal(receiver, derived);
derived.field = 12;
equal(receiver, derived);
equal(derived.value, 12);
equal(reads, 1);
equal(writes, 1);
let proxyReceiver;
const proxyPrototype = new Proxy({}, {
    get(target, key, r) { proxyReceiver = r; return key === "field" ? 31 : undefined; },
    set(target, key, value, r) { proxyReceiver = r; return Reflect.set(target, key, value, r); }
});
const proxyChild = Object.create(proxyPrototype);
equal(proxyChild.field, 31);
equal(proxyReceiver, proxyChild);
proxyChild.field = 32;
equal(proxyReceiver, proxyChild);
equal(proxyChild.field, 32);

const fixed = Object.seal({field: 1});
fixed.field = 2;
equal(fixed.field, 2);
throws(() => { fixed.newField = 3; });
Object.freeze(fixed);
throws(() => { fixed.field = 4; });
equal(fixed.field, 2);
equal(Function("o", "o.field = 99; return o.field;")(fixed), 2);

const shared = {value: 13};
const array = [shared, 2, 3, 4];
equal(array[0], shared);
equal(array.pop(), 4);
array[3] = shared; // In-capacity append with a normal prototype.
equal(array.length, 4);
equal(array[3], shared);
array[0] = array[0];
equal(array[0], shared);
array[1] = shared;
equal(array[1], shared);
array[-1] = 8;
array[1.5] = 9;
array[4294967295] = 10;
equal(array[-1], 8);
equal(array[1.5], 9);
equal(array[4294967295], 10);
equal(array.length, 4);
const symbol = Symbol();
array[symbol] = 17;
equal(array[symbol], 17);

const inherited = [1, 2];
const arrayProto = Object.create(Array.prototype);
let assigned;
Object.defineProperty(arrayProto, "2", {
    get() { return 44; }, set(v) { assigned = v; }, configurable: true
});
Object.setPrototypeOf(inherited, arrayProto);
inherited[2] = 45; // Must call prototype setter instead of extending dense data.
equal(assigned, 45);
equal(inherited.length, 2);
equal(inherited[2], 44);
equal(Object.hasOwn(inherited, "2"), false);
inherited[1] = 46;
equal(inherited[1], 46);

const lengthGuard = [1, 2, 3, 4];
lengthGuard.pop();
Object.defineProperty(lengthGuard, "length", {writable: false});
throws(() => { lengthGuard[3] = 5; });
lengthGuard[1] = 6;
equal(lengthGuard[1], 6);
equal(lengthGuard.length, 3);
const sealedArray = Object.seal([1, 2, 3]);
sealedArray[1] = 8;
equal(sealedArray[1], 8);
throws(() => { sealedArray[3] = 9; });

const sparse = [1, 2, 3];
delete sparse[1];
Object.setPrototypeOf(sparse, Object.assign(Object.create(Array.prototype), {1: 77}));
equal(sparse[1], 77);
Object.defineProperty(sparse, "0", {get() { return 99; }});
equal(sparse[0], 99);
const proxyArray = new Proxy([1, 2], {
    get(target, key, r) { return Reflect.get(target, key, r); },
    set(target, key, value, r) { return Reflect.set(target, key, value, r); }
});
proxyArray[1]++;
equal(proxyArray[1], 3);
let conversions = 0;
const key = {toString() { conversions++; return "2"; }};
const increment = [1, 2, 3];
equal(increment[key]++, 3); // get_array_el3 must convert the key exactly once.
equal(conversions, 1);
equal(increment[2], 4);
equal("abc".length, 3);
equal("abc"[1], "b");
throws(() => null.field);
throws(() => undefined[0]);
console.log("asm fast paths: " + checks + " checks passed");
