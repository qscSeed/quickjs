/* Cache transitions and numeric edge cases; also run with the C interpreter. */
'use strict';
let checks = 0, signature = 0;
function same(a, b) {
    checks++;
    const text = Object.is(a, -0) ? '-0' : String(a);
    for (let i=0;i<text.length;i++) signature=(signature*31+text.charCodeAt(i))|0;
    signature=(signature*31+124)|0;
    if (!Object.is(a, b)) throw Error('got ' + a + ', expected ' + b);
}
const operations = [
    ['+', (a,b)=>a+b], ['-', (a,b)=>a-b], ['*', (a,b)=>a*b],
    ['&', (a,b)=>a&b], ['|', (a,b)=>a|b], ['^', (a,b)=>a^b],
    ['<<', (a,b)=>a<<b], ['>>', (a,b)=>a>>b], ['>>>', (a,b)=>a>>>b],
    ['<', (a,b)=>a<b], ['<=', (a,b)=>a<=b], ['>', (a,b)=>a>b],
    ['>=', (a,b)=>a>=b], ['==', (a,b)=>a==b], ['!=', (a,b)=>a!=b],
    ['===', (a,b)=>a===b], ['!==', (a,b)=>a!==b],
];
const values = [0, -0, 1, -1, 2147483647, -2147483648, 1.5, NaN, Infinity, -Infinity];
for (const [op, apply] of operations) {
    const expr = Function('a','b','return a ' + op + ' b');
    for (const a of values) for (const b of values) same(expr(a,b), apply(a,b));
}
same((a=>a+1)(2147483647), 2147483648);
same((a=>a-1)(-2147483648), -2147483649);
same((a=>a*0)(-1), -0);
same((a=>a+'x')(3), '3x');
same((a=>a+1)({valueOf(){return 4}}), 5);
for (const x of [false,true,null,undefined,0,1,-1,NaN,'','a',{},1n]) {
    same((a=>a?7:8)(x), Boolean(x)?7:8);
    same((a=>!a?7:8)(x), Boolean(x)?8:7);
}
same((function(a){a=17;let b=19; b=a+b;return b})(1),36);
same((function(){let a=1,b=2,c=3,d=4,e=5;a=b;b=c;c=d;d=e;e=6;return a+b+c+d+e})(),20);
let saved;
same((function(){let a={x:9}; saved=()=>a; return a.x})(),9);
same(saved().x,9);
same((function(){try {throw {x:12}}catch(e){return e.x}finally{saved=()=>15}})(),12);
same(saved(),15);
same((function*(){yield 21;return 22})().next().value,21);
let calls=0;
const o={get x(){calls++;return 23}};
same((a=>a.x+1)(o),24);same(calls,1);
// Fixed from pristine C: detect errors shared by both compiled expressions.
if (signature !== -1045143274) throw Error('numeric/transition signature: '+signature);
print('asm top cache: '+checks+' checks passed');
