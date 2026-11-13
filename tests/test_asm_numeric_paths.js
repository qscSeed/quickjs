/* Coercion, exceptions and owned operands around cached numeric fast paths. */
'use strict';
let checks=0;
function same(a,b){checks++;if(!Object.is(a,b))throw Error('got '+a+', expected '+b);}
function div(a,b){return a/b;}
function neg(a){return -a;}
for(const [a,b,want] of [[1,2,.5],[6,3,2],[-2147483648,1,-2147483648],
 [-2147483648,-1,2147483648],[0,-1,-0],[1,0,Infinity],[-1,0,-Infinity],
 [0,0,NaN],[Infinity,Infinity,NaN],[1,-0,-Infinity],[-0,2,-0],
 [true,2,.5],[null,1,0],[undefined,1,NaN],['9','2',4.5],[7n,2n,3n]]) same(div(a,b),want);
for(const [a,want] of [[0,-0],[-0,0],[true,-1],[false,-0],[null,-0],
 [undefined,NaN],[-2147483648,2147483648],[1.5,-1.5],[Infinity,-Infinity],
 [NaN,NaN],['3',-3],[3n,-3n]]) same(neg(a),want);
let order=[];
same(div({[Symbol.toPrimitive](hint){order.push('left:'+hint);return 9}},
 {valueOf(){order.push('right');return 2}}),4.5);
same(order.join(','),'left:number,right');
order=[];
try{div({valueOf(){order.push('left');throw Error('numeric-left')}},
 {valueOf(){order.push('right');return 2}});}catch(e){same(e.message,'numeric-left');}
same(order.join(','),'left');
for(const thunk of [()=>div(1n,0n),()=>div(1n,2),()=>div(1,2n),()=>neg(Symbol())]){
 let caught=false;try{thunk()}catch(e){caught=e instanceof TypeError||e instanceof RangeError}same(caught,true);
}
let conversions=0;
same(neg({valueOf(){conversions++;return -0}}),0);same(conversions,1);
function nested(a){return div({valueOf(){return neg(a)}},2)}
same(nested(5),-2.5);
same(div({valueOf(){return {}} ,toString(){return '8'}},2),4);
/* Both-double, mixed-number, overflow and coercion transitions use the same
   bytecodes; exercise their results without baking the compiler CFG in. */
function add(a,b){return a+b;}
function mul(a,b){return a*b;}
for(const [a,b,sum,product] of [
 [1.5,2.5,4,3.75],[1.5,2,3.5,3],[2,1.5,3.5,3],
 [2147483647,1,2147483648,2147483647],
 [-2147483648,-1,-2147483649,2147483648],
 [2147483647,2147483647,4294967294,4611686014132420609],
 [0,-1,-1,-0],[-0,-0,-0,0],[-0,2,2,-0],
 [Infinity,-Infinity,NaN,-Infinity],[Infinity,0,Infinity,NaN],
 [NaN,2,NaN,NaN],[1e308,1e308,Infinity,Infinity],
 ['3',2,'32',6],[true,2,3,2],[null,2,2,0],
 [undefined,2,NaN,NaN],[3n,2n,5n,6n]]) {
 same(add(a,b),sum);same(mul(a,b),product);
}
for(const op of [add,mul]){
 order=[];
 same(op({valueOf(){order.push('left');return 1.5}},
         {valueOf(){order.push('right');return 2.5}}),op===add?4:3.75);
 same(order.join(','),'left,right');
 let threw=false;try{op(1n,2)}catch(e){threw=e instanceof TypeError}same(threw,true);
}
print('asm numeric paths: '+checks+' checks passed');
