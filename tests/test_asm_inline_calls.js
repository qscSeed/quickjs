/* Exercise frame shapes on both sides of compact-call entry inlining. */
'use strict';
let checks = 0;
function check(value) {
    checks++;
    if (!value) throw Error('inline call check ' + checks);
}
const token = { value: 17 };
function zero() { return token; }
function one(a) { return a; }
function two(a, b) { return b; }
function three(a, b, c) { return c; }
function padded(a, b, c) { return [a, b, c]; }
function capture(a) {
    let local;
    function read() { return [a, local]; }
    local = token;
    return read;
}
for (let locals = 0; locals <= 16; locals++) {
    const names = Array.from({ length: locals }, (_, i) => 'slot' + i);
    const body = (locals ? 'var ' + names.join(',') + ';' : '') +
        'return a === b && ' + names.map(n => n + ' === undefined').concat('true').join(' && ') + ';';
    const frame = new Function('a', 'b', body);
    for (let i = 0; i < 32; i++) {
        check(zero() === token);
        check(one(token) === token);
        check(two(null, token) === token);
        check(three(null, undefined, token) === token);
        check(frame(token, token));
        const values = padded(token);
        check(values[0] === token && values[1] === undefined && values[2] === undefined);
        // Read captured values after the defining native frame has returned.
        const read = capture(token), captured = read();
        check(captured[0] === token && captured[1] === token);
    }
}
print('asm inline calls: ' + checks + ' checks passed');
