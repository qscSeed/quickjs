var checks = 0;
function check(ok) { checks++; if (!ok) throw Error('apply check ' + checks); }
function collect() { 'use strict'; return [this, ...arguments]; }
var receiver = {};
for (var n = 0; n <= 6; n++) {
    var args = Array.from({length:n}, (_, i) => i + 1);
    var result = collect.apply(receiver, args);
    check(result[0] === receiver && result.length === n + 1);
    check(result.slice(1).every((v, i) => v === args[i]));
    check(args.length === n && args.every((v, i) => v === i + 1));
}
check(collect.apply(null, [17])[0] === null);
check(collect.apply(undefined, [19])[0] === undefined);
check(collect.apply(3, [23])[0] === 3);
check(collect.apply(null, null).length === 1);
check(collect.apply(null, undefined).length === 1);
function mutate(a, b) { arguments[0] = 31; b = 37; return a + b; }
var unchanged = [1, 2];
check(mutate.apply(null, unchanged) === 68 && unchanged[0] === 1 && unchanged[1] === 2);
check((function(a,b) { a=41; return collect.apply(null, arguments)[1]; })(1,2) === 41);
check((function(a,b) { arguments.length=1; return collect.apply(null, arguments).length; })(1,2) === 2);
var order = '';
var arrayLike = {
    get length() { order += 'L'; return 2; },
    get 0() { order += '0'; return 43; },
    get 1() { order += '1'; return 47; }
};
check(collect.apply(null, arrayLike)[2] === 47 && order === 'L01');
order = '';
check((function(a,b) {
    Object.defineProperty(arguments, 'length', {get(){order+='L';return 1}});
    return collect.apply(null, arguments).length;
})(1,2) === 2 && order === 'L');
var holes = [1,,3];
Object.setPrototypeOf(holes, {get 1(){order+='P';return 53}});
order = '';
check(collect.apply(null, holes)[2] === 53 && order === 'P');
var proxied = new Proxy([1,2], {get(target,key,receiver){order += key;return Reflect.get(target,key,receiver)}});
order = '';
check(collect.apply(null, proxied)[2] === 2 && order === 'length01');
var bad = {};
try { collect.apply(null, {get length(){throw bad}}); check(false); }
catch(e) { check(e === bad); }
try { Function.prototype.apply.call(3, null, {get length(){check(false)}}); check(false); }
catch(e) { check(e instanceof TypeError); }
var iterable = [59];
Object.defineProperty(iterable, Symbol.iterator, {get(){throw Error('not used by apply')}});
check(collect.apply(null, iterable)[1] === 59);
check(collect.apply(null, new Uint8Array([61]))[1] === 61);
check(collect.bind(receiver).apply(null, [67])[0] === receiver);
check(new Proxy(collect,{}).apply(receiver, [71])[1] === 71);
var marker = {}, finalized = 0;
function throws(a) { try { throw marker; } finally { finalized++; } }
try { throws.apply(null,[{}]); check(false); } catch(e) { check(e === marker && finalized === 1); }
function Ctor(a,b) { this.sum=a+b; this.target=new.target; }
check(new Ctor(...[2,3]).sum === 5);
class Derived extends Ctor {}
check(new Derived(...[5,7]).target === Derived);
check(Reflect.apply(collect, receiver, [73])[1] === 73);
try { Reflect.apply(collect,null,null); check(false); } catch(e) { check(e instanceof TypeError); }
print('asm apply paths: ' + checks + ' checks passed');
