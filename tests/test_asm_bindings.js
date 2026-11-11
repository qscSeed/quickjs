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
function typeError(fn){checks++;try{fn()}catch(e){if(e instanceof TypeError)return;throw e}throw Error('missing TypeError')}
{
    const owned = {value: 41};
    const read = () => owned;
    const write = v => { owned = v };
    same(read(), owned); typeError(() => write({})); same(read(), owned);
}
{
    let cell = {value: 43};
    const read = () => cell, write = v => {cell = v; return cell};
    same(write(cell), cell);
    const replacement = {value: 47}; same(write(replacement), replacement); same(read(), replacement);
}
const writeMissingStrict = Function('v', '"use strict"; asmMissingWrite = v');
referenceError(() => writeMissingStrict({value: 53}));
same('asmMissingWrite' in globalThis, false);
const assigned = {value: 59};
Function('v', 'asmSloppyWrite = v')(assigned); same(globalThis.asmSloppyWrite, assigned);
delete globalThis.asmSloppyWrite;
const thrown = {value: 61};
Object.defineProperty(globalThis, 'asmThrowingWrite', {configurable:true,set(v){same(v,assigned);throw thrown}});
try { Function('v','asmThrowingWrite = v')(assigned); throw Error('setter did not throw') }
catch(e){same(e,thrown)}
delete globalThis.asmThrowingWrite;
print('asm bindings: '+checks+' checks passed');
