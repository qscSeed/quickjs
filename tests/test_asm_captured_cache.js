var checks = 0;
function check(ok) { checks++; if (!ok) throw Error('captured cache check ' + checks); }
function makeAttached(test) {
    var a=1, b=2, c=3, d=4, e=5, object={value:7}, fraction=1.5, text='abc';
    function read() { return [a+b+c+d+e, object.value+fraction, text.length]; }
    check(read().join() === '15,8.5,3');
    a=11; e=19; object={value:23}; fraction=-0; text='中文';
    check(read().join() === '39,23,2');
    return { read, mutate(){ b=31; object.value=37; fraction=0.5; } };
}
var captured=makeAttached();
check(captured.read().join() === '39,23,2');
captured.mutate();
check(captured.read().join() === '68,37.5,2');
function lexical() {
    let read=()=>value;
    try { read(); check(false); } catch(e) { check(e instanceof ReferenceError); }
    let value={answer:41};
    check(read().answer === 41);
    return read;
}
check(lexical()().answer === 41);
function mixed() {
    var a=1.25, b=-0, c=Infinity, d=NaN, e=1n<<100n, f=Symbol('captured');
    return function(){return [a+2, Object.is(b,-0), c>0, Number.isNaN(d), !e, typeof f]};
}
check(mixed()().join() === '3.25,true,true,true,false,symbol');
function exceptionRead() {
    let read=()=>slot;
    try { read(); check(false); } catch(e) { check(e instanceof ReferenceError); }
    let slot=43;
    return read;
}
check(exceptionRead()() === 43);
function operations(a,b,c,d,e,f) {
    return function(x, mode) {
        switch(mode) {
        case 0:return x+a;
        case 1:return x*b;
        case 2:return x+c;
        case 3:return x*d;
        case 4:return x+e;
        default:return x*f;
        }
    };
}
var math=operations(2,3,4,5,6,7);
for(var i=0;i<6;i++) check(math(11,i)===[13,33,15,55,17,77][i]);
check(Object.is(operations(0,-1,0,0,0,0)(0,1),-0));
check(operations(1,0,0,0,0,0)(2147483647,0)===2147483648);
check(operations(0,-1,0,0,0,0)(-2147483648,1)===2147483648);
check(operations(0,46341,0,0,0,0)(46341,1)===2147488281);
check(operations('str',0,0,0,0,0)(7,0)==='7str');
check(operations(0,0.5,0,0,0,0)(3,1)===1.5);
var order='';
var coercing=operations({[Symbol.toPrimitive](hint){order+=hint;return 13}},0,0,0,0,0);
check(coercing(1,0)===14 && order==='default');
try{operations(Symbol('no'),0,0,0,0,0)(1,0);check(false)}catch(e){check(e instanceof TypeError)}
print('asm captured cache: ' + checks + ' checks passed');
function comparisons(a,b,c,d,e,f) {
    return function(x, i) {
        switch(i) {
        case 0:return x<=a;
        case 1:return x<b;
        case 2:return x<=c;
        case 3:return x<d;
        case 4:return x<=e;
        default:return x<f;
        }
    };
}
var limits=[-2147483648,-1,0,1,2147483647,46341];
var compare=comparisons.apply(null,limits);
for(var i=0;i<6;i++) for(var x of [-2147483648,-1,-0,0,1,46341,2147483647,2147483648]) {
    var value=compare(x,i);
    check(typeof value==='boolean' && value===(i%2 ? x<limits[i] : x<=limits[i]));
}
for(var value of [NaN,Infinity,-Infinity,-0,0.5,'3',true,null,undefined,4n,1n<<100n]) {
    check(comparisons(value,0,0,0,0,0)(3,0)===(3<=value));
    check(comparisons(0,value,0,0,0,0)(3,1)===(3<value));
}
var compareOrder='';
var compareRight={ [Symbol.toPrimitive](hint){compareOrder+='R'+hint;return 5;} };
var compareLeft={ [Symbol.toPrimitive](hint){compareOrder+='L'+hint;return 4;} };
check(comparisons(compareRight,0,0,0,0,0)(compareLeft,0) && compareOrder==='LnumberRnumber');
try{comparisons(Symbol('right'),0,0,0,0,0)(1,0);check(false)}catch(e){check(e instanceof TypeError)}
(function(){
    var read=x=>x<=bound;
    try{read(1);check(false)}catch(e){check(e instanceof ReferenceError)}
    let bound=3;
    check(read(3) && !read(4));
})();
print('asm captured comparisons: ' + checks + ' total checks passed');

function bounded(limit) {
    return {run(){var sum=0;for(var i=0;i<=limit;i++)sum+=i;return sum;},set(n){limit=n;}};
}
var boundedLoop=bounded(10);
check(boundedLoop.run()===55);
boundedLoop.set(20);
check(boundedLoop.run()===210);
var boundConversions=0;
check(bounded({valueOf(){boundConversions++;return 4}}).run()===10 && boundConversions===6);
print('asm captured branch checks: '+checks+' total checks passed');
