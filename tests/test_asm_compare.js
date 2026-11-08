/* Equality fast cases, coercion fallbacks and live-reference ownership. */
'use strict';
let checks=0, signature=0;
function check(value, expected) {
    checks++;
    if (value !== expected) throw Error('comparison check '+checks);
}
const shared={}, symbol=Symbol('s');
const values=[null,undefined,false,true,0,-0,1,-1,NaN,Infinity,1.5,
    '', '1', 'x', 'λ', 0n,1n,123456789012345678901234n,symbol,Symbol.for('s'),
    shared,shared,{},[],()=>1,Object(1),Object('1'),{valueOf(){return 1}}];
const eq=(a,b)=>a==b, ne=(a,b)=>a!=b, strict=(a,b)=>a===b, notStrict=(a,b)=>a!==b;
for(const fn of [eq,ne,strict,notStrict])
    for(const a of values) for(const b of values) {
        const result=fn(a,b);
        signature=(Math.imul(signature,31)+(result?1:0))|0;
        checks++;
    }
// Fixed from pristine C; catches errors shared across compiled expressions.
if(signature!==-1878910464)throw Error('equality matrix: '+signature);
let calls=0;
const conversion={valueOf(){calls++;return 1}};
check(eq(conversion,1),true);check(calls,1);
check(eq(conversion,null),false);check(calls,1);
check(strict(conversion,1),false);check(calls,1);
check(eq(conversion,conversion),true);check(calls,1);
const proxy=new Proxy({}, {get(){throw Error('unexpected proxy get')}});
check(eq(proxy,proxy),true);check(eq(proxy,null),false);check(strict(proxy,{}),false);
let threw=false;
try{eq({valueOf(){throw 42}},1)}catch(e){threw=e===42}
check(threw,true);
const a={}, b={};
check((x=>x===null)(a),false);
check((x=>x!==undefined)(a),true);
check((x=>null==x)(a),false);
check((x=>undefined!=x)(a),true);
check((x=>x==b)(a),false);
print('asm comparisons: '+checks+' checks passed');
