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
print('asm numeric paths: '+checks+' checks passed');
