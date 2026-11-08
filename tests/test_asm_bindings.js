/* Initialized and unresolved globals, TDZ, and strict/non-strict receivers. */
let checks=0;
function same(a,b){checks++;if(!Object.is(a,b))throw Error('binding check '+checks)}
function referenceError(fn){checks++;try{fn()}catch(e){if(e instanceof ReferenceError)return;throw e}throw Error('missing ReferenceError')}
{
    const probe=()=>local;
    referenceError(probe);
    let local=17;
    same(probe(),17);
}
let asmEarlyLexical=17;
same(Function('return asmEarlyLexical')(),17);
same(Function('return typeof asmEarlyLexical')(),'number');
same(Function('return typeof asmNeverDeclared')(),'undefined');
referenceError(Function('return asmNeverDeclared'));
let getterCalls=0, backing=21;
Object.defineProperty(globalThis,'asmAccessor',{configurable:true,
    get(){getterCalls++;return backing},set(x){backing=x}});
const readAccessor=Function('return asmAccessor');
same(readAccessor(),21);same(getterCalls,1);
Function('asmAccessor=22')();same(readAccessor(),22);same(getterCalls,2);
delete globalThis.asmAccessor;
same(Function('return typeof asmAccessor')(),'undefined');referenceError(readAccessor);
globalThis.asmMutable=31;
const readMutable=Function('return asmMutable');
same(readMutable(),31);
globalThis.asmMutable=32;same(readMutable(),32);
Object.defineProperty(globalThis,'asmMutable',{configurable:true,get(){return 33}});
same(readMutable(),33);
delete globalThis.asmMutable;referenceError(readMutable);
const strict=Function('"use strict"; return this');
const sloppy=Function('return this');
const object={}, proxy=new Proxy({}, {get(){throw Error('unexpected receiver trap')}});
for(const value of [object,proxy]){same(strict.call(value),value);same(sloppy.call(value),value)}
for(const value of [undefined,null,0,1,'','x',true,Symbol('s'),1n]){
    same(strict.call(value),value);
    const boxed=sloppy.call(value);
    if(value==null)same(boxed,globalThis);
    else {same(typeof boxed,'object');same(boxed.valueOf(),value)}
}
print('asm bindings: '+checks+' checks passed');
