/* Constructor entry/exit ownership, arguments, new.target and fallback semantics. */
var checks = 0;
function check(value) { checks++; if (!value) throw Error('constructor check ' + checks); }

function Base(a, b) {
    this.a = a;
    this.b = b;
    this.target = new.target;
    this.count = arguments.length;
}
var one = new Base(17);
check(one.a === 17 && one.b === undefined && one.count === 1 && one.target === Base);
var extra = new Base(1, 2, 3, 4);
check(extra.a === 1 && extra.b === 2 && extra.count === 4);
check(Object.getPrototypeOf(extra) === Base.prototype);
function Mapped(a, b) { arguments[0] = 19; this.answer = a; }
check(new Mapped(1).answer === 19);

for (var value of [undefined, null, false, true, 0, -0, 12, 1.5, NaN,
                    Infinity, 'owned primitive', Symbol('owned'), 12345678901234567890n]) {
    function Primitive() { this.ok = 23; return value; }
    check(new Primitive().ok === 23);
}
var object = { answer: 47 };
function Explicit() { this.unused = {}; return object; }
check(new Explicit() === object);
function ReturnThis() { this.answer = 29; return this; }
check(new ReturnThis().answer === 29);
function Capture(a, b) { this.f = function() { return ++a + (b || 0); }; }
var captured = new Capture(5);
check(captured.f() === 6 && captured.f() === 7);
function Eval(a) { var b = 3; this.answer = eval('a+b'); }
check(new Eval(8).answer === 11);

class ClassBase {
    constructor(a, b) { this.a = a; this.b = b; this.target = new.target; }
}
class Derived extends ClassBase {
    constructor(a) { super(a); this.after = 31; }
}
var derived = new Derived(7);
check(derived.a === 7 && derived.b === undefined && derived.after === 31);
check(derived.target === Derived && derived instanceof ClassBase && derived instanceof Derived);
class DefaultDerived extends ClassBase {}
check(new DefaultDerived(9, 10).b === 10);
var prototypeReads = 0;
var wrappedDerived = new Proxy(Derived, {
    get(target, key, receiver) {
        if (key === 'prototype') prototypeReads++;
        return Reflect.get(target, key, receiver);
    }
});
var wrapped = new wrappedDerived(11);
check(wrapped.a === 11 && wrapped.target === wrappedDerived && prototypeReads === 1);
var getterMarker = {};
var badTarget = new Proxy(Derived, {
    get(target, key, receiver) {
        if (key === 'prototype') throw getterMarker;
        return Reflect.get(target, key, receiver);
    }
});
try { new badTarget(); check(false); } catch (e) { check(e === getterMarker); }
class ExplicitDerived extends ClassBase { constructor() { return object; } }
check(new ExplicitDerived() === object);
class BadDerived extends ClassBase { constructor() { return 5; } }
try { new BadDerived(); check(false); } catch (e) { check(e instanceof TypeError); }
class Twice extends ClassBase { constructor() { super(); super(); } }
try { new Twice(); check(false); } catch (e) { check(e instanceof ReferenceError); }

function Alternate() {}
var alternate = Reflect.construct(Base, [41], Alternate);
check(Object.getPrototypeOf(alternate) === Alternate.prototype && alternate.target === Alternate);
var bound = Base.bind(null, 13);
check(new bound().a === 13);
var proxy = new Proxy(Base, {});
check(new proxy(14).target === proxy);
check(new Date(0).getTime() === 0 && new Array(2).length === 2);
function NoPrototype() { this.ok = 37; }
NoPrototype.prototype = 4;
check(Object.getPrototypeOf(new NoPrototype()) === Object.prototype);

var marker = {}, finallyRan = 0;
function Throwing() { this.owned = {}; try { throw marker; } finally { finallyRan++; } }
try { new Throwing(); check(false); } catch (e) { check(e === marker && finallyRan === 1); }
check(new Base(43).a === 43);
function Recursive(n) { this.child = n ? new Recursive(n - 1) : null; }
var tree = new Recursive(150);
for (var i = 0; tree.child; i++) tree = tree.child;
check(i === 150);
check(new (function() { this.answer = 53; })().answer === 53);
try { new (() => 0); check(false); } catch (e) { check(e instanceof TypeError); }
try { ClassBase(); check(false); } catch (e) { check(e instanceof TypeError); }

print('asm constructors: ' + checks + ' checks passed');
