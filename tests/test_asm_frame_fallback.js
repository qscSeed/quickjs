/* Nonordinary bytecode functions use the C entry with the original ABI lanes. */
'use strict';
let checks = 0;
function check(value) {
    checks++;
    if (!value) throw Error('frame fallback check ' + checks);
}
function take(iterator, values) {
    for (let value of values) {
        let step = iterator.next();
        check(!step.done);
        check(step.value === value);
    }
    check(iterator.next().done);
}
function* g0() { check(this === undefined); yield arguments.length; }
function* g1(a) { check(arguments.length === 1); yield a; }
function* g2(a, b) { check(arguments.length === 2); yield a; yield b; }
function* g3(a, b, c) { check(arguments.length === 3); yield a; yield b; yield c; }
function tail(a, b, c) { return g3(a, b, c); }
const holder = {
    *method(a, b, c, d, e) {
        check(this === holder);
        check(arguments.length === 5);
        yield a; yield b; yield c; yield d; yield e;
    },
    tail(a, b, c, d, e) { return this.method(a, b, c, d, e); }
};
for (let i = 0; i < 32; i++) {
    let object = { i }, text = 'argument-' + i, symbol = Symbol(text);
    take(g0(), [0]);
    take(g1(object), [object]);
    take(g2(object, text), [object, text]);
    take(g3(object, text, symbol), [object, text, symbol]);
    take(tail(object, text, symbol), [object, text, symbol]);
    take(holder.method(object, text, symbol, null, i), [object, text, symbol, null, i]);
    take(holder.tail(object, text, symbol, undefined, i), [object, text, symbol, undefined, i]);
}
print('asm frame fallback: ' + checks + ' checks passed');
