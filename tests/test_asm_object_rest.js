/* Dynamic copy_data_properties operands must see the current cached top,
 * including generator entry where the reserved memory cell can be stale. */
'use strict';
let checks = 0;
function check(value, expected) {
    if (Reflect.ownKeys(value).join(',') !== Reflect.ownKeys(expected).join(','))
        throw Error('rest keys differ');
    for (const key of Reflect.ownKeys(expected)) {
        if (value[key] !== expected[key]) throw Error('rest value differs');
        const d = Object.getOwnPropertyDescriptor(value, key);
        if (!d.enumerable || !d.writable || !d.configurable)
            throw Error('rest descriptor differs');
    }
    checks++;
}
const source = {a: 3, b: 4};
Object.defineProperty(source, 'x', {value: 99});
class C {
    static *all({...rest}) { check(rest, {a: 3, b: 4}); }
    static *exclude({a, ...rest}) { check(rest, {b: 4}); }
    *computed({['b']: b, ...rest}) { check(rest, {a: 3}); }
}
function ordinary({...rest}) { check(rest, {a: 3, b: 4}); }
function *generator(source) {
    const {a, ...rest} = source;
    check(rest, {b: 4});
    yield rest;
    check({...rest, c: 5}, {b: 4, c: 5});
}
for (let i = 0; i < 100; i++) {
    C.all(source).next();
    C.exclude(source).next();
    new C().computed(source).next();
    ordinary(source);
    const iterator = generator(source);
    iterator.next();
    iterator.next();
    const {a, ...rest} = source;
    check(rest, {b: 4});
    check({...source}, {a: 3, b: 4});
}
if (checks !== 800) throw Error('missing rest checks');
print('object rest: ' + checks + ' checks');
