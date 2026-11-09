var checks = 0;
function check(ok) { checks++; if (!ok) throw Error('truthy check ' + checks); }
var coercions = 0;
var values = [false, true, null, undefined, 0, -1, 0.0, -0, NaN,
              Infinity, -Infinity, Number.MIN_VALUE, '', 'abc', '中文', {}, [],
              new Boolean(false), Symbol('truthy'), 0n, -1n, 1n << 100n,
              'a'.repeat(100) + 'b'.repeat(100),
              { valueOf() { coercions++; throw Error('unexpected conversion'); } }];
function branch(value) { if (value) return 1; return 0; }
function inverse(value) { if (!value) return 1; return 0; }
for (var value of values) {
    var expected = Number(Boolean(value));
    check(branch(value) === expected);
    check(inverse(value) === 1 - expected);
    check((value ? 1 : 0) === expected);
    check((!value) === !Boolean(value));
    check((value && 19) === (expected ? 19 : value) || Object.is(value && 19, value));
}
check(coercions === 0);
var fresh = 0;
if ({}) fresh++;
if (new String('')) fresh++;
if ('a'.repeat(100) + 'b'.repeat(100)) fresh++;
if (!new Boolean(false)) fresh += 100;
check(fresh === 3);
print('asm truthy paths: ' + checks + ' checks passed');
