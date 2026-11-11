/* Multi-service bytecodes: coercion, dynamic lookup and abrupt completions. */
let checks=0;
function same(a,b){checks++;if(!Object.is(a,b))throw Error('got '+String(a)+', expected '+String(b));}
function throws(f,text){let found=false;try{f()}catch(e){found=true;if(text)same(e.message,text)}same(found,true)}
function localAdd(a,b){a+=b;return a}
function localInc(a){++a;return a}
function localDec(a){--a;return a}
for(const [a,b,want] of [[1,2,3],[2147483647,1,2147483648],[-2147483648,-1,-2147483649],
 [1.25,.5,1.75],[1,1.5,2.5],['a','b','ab'],[1,'2','12'],[1n,2n,3n]])same(localAdd(a,b),want);
for(const [a,want] of [[2147483647,2147483648],[-1,0],[1.5,2.5],['2',3],[2n,3n]])same(localInc(a),want);
for(const [a,want] of [[-2147483648,-2147483649],[0,-1],[1.5,.5],['2',1],[2n,1n]])same(localDec(a),want);
let events=[];
same(localAdd({valueOf(){events.push('lhs');return 4}},{valueOf(){events.push('rhs');return 5}}),9);
same(events.join(','),'lhs,rhs');
for(const f of [()=>localAdd(Symbol(),1),()=>localInc(Symbol()),()=>localDec(Symbol()),()=>localAdd(1n,1)])throws(f);
throws(()=>localInc({valueOf(){throw Error('inc')}}),'inc');
throws(()=>localAdd({valueOf(){throw Error('left')}},{valueOf(){throw Error('right')}}),'left');
function strings(n){let s='';for(let i=0;i<n;i++)s+='x';return s}same(strings(300).length,300);
let conversions=0;const key={toString(){conversions++;return 'v'}};
let target={v:3};target[key]+=4;same(target.v,7);same(conversions,1);
let setValue=0;let name='z';const methods={ [name](a){return a+1},get value(){return setValue},set value(v){setValue=v}};
same(methods.z(4),5);methods.value=12;same(methods.value,12);same(methods.z.name,'z');
events=[];const badKey={toString(){events.push('key');throw Error('key')}};
throws(()=>({[badKey](){}}),'key');same(events.join(','),'key');
let outer=11;let scope={outer:4,[Symbol.unscopables]:{outer:true}};
with(scope){same(outer,11)}
scope[Symbol.unscopables].outer=false;with(scope){same(outer,4);outer=6;same(outer,6)}same(scope.outer,6);
let lookup=[];const proxy=new Proxy({v:7},{has(o,k){lookup.push('has:'+String(k));return Reflect.has(o,k)},get(o,k,r){return Reflect.get(o,k,r)}});
with(proxy){same(v,7);v=8;same(delete v,true)}same(proxy.v,undefined);same(lookup.indexOf('has:v')>=0,true);
function direct(){let x=3;return eval('x+4')}same(direct(),7);
function spreadEval(){let x=4;return eval(...['x+5'])}same(spreadEval(),9);
function sum(a,b){return this.k+a+b}same(sum.apply({k:1},[2,3]),6);same(sum.call({k:2},3,4),9);
let packed=[1,...[2,3],4];same(packed.join(','),'1,2,3,4');
let closed=0;function* values(){try{yield 1;yield 2}finally{closed++}}
for(const v of values()){same(v,1);break}same(closed,1);
throws(()=>{for(const v of values())throw Error('body')},'body');same(closed,2);
const g=values();same(g.next().value,1);same(g.return(9).value,9);same(closed,3);
function cleanup(){try{try{throw Error('first')}finally{events.push('inner')}}finally{events.push('outer')}}
events=[];throws(cleanup,'first');same(events.join(','),'inner,outer');
class Base{constructor(x){this.x=x}method(){return this.x}}
class Derived extends Base{constructor(...args){super(...args)}method(){return super.method()+1}}
same(new Derived(8).method(),9);same(new (class extends Derived{})(9).method(),10);
function nestedCatch(){let x='a';try{throw 1}catch(e){try{throw 2}catch(f){x+=e+f}}return x}same(nestedCatch(),'a3');
print('asm protocols: '+checks+' checks passed');
