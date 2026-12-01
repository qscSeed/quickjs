"use strict";
function chars(n) {
    const s = "mixed ASCII & \u4e2d.";
    let r = 0;
    for (let i = 0; i < n; ++i) r = (r + s.charCodeAt(i & 15)) | 0;
    return r;
}
function ints(n) {
    let r = 7;
    for (let i = 0; i < n; ++i) r = Math.imul(r, 65599) + i | 0;
    return r;
}
function roots(n) {
    let r = 0;
    for (let i = 0; i < n; ++i) r += Math.sqrt((i & 4095) + 0.5);
    return r | 0;
}
function pushes(n) {
    let r = 0;
    for (let k = 0; k < n / 1024; ++k) {
        const a = [];
        for (let i = 0; i < 1024; ++i) a.push(i);
        r = (r + a[777] + a.length) | 0;
    }
    return r;
}
for (const f of [chars, ints, roots, pushes]) {
    f(32768);
    const begin = performance.now();
    const sum = f(2097152);
    print(f.name, performance.now()-begin, sum);
}

function otherNative(n) { let s=0; for(let i=0;i<n;i++) s=(s+Math.abs((i&127)-63))|0; return s; }
function bump(i) { return i+1; }
function jsCalls(n) { let s=0; for(let i=0;i<n;i++) s=(s+bump(i))|0; return s; }
for(const f of [otherNative,jsCalls]) { f(65536); let t=performance.now(),v=f(8388608); print(f.name,performance.now()-t,v); }
function slowSqrt(n) { let s=0; for(let i=0;i<n;i++) s+=Math.sqrt("1024"); return s|0; }
function slowImul(n) { let s=0; for(let i=0;i<n;i++) s=(s+Math.imul((i&1023)+0.25,7))|0; return s; }
function slowChars(n) { const s="abcdefgh"; let r=0; for(let i=0;i<n;i++) r+=s.charCodeAt((i&7)+0.5); return r|0; }
function slowPush(n) { let s=0; for(let k=0;k<n/128;k++) { const a=[]; for(let i=0;i<128;i++) a.push(i,i+1); s=(s+a.length+a[33])|0; } return s; }
for(const f of [slowSqrt,slowImul,slowChars,slowPush]) {
    f(32768); const t=performance.now(),v=f(1048576);
    print(f.name,performance.now()-t,v);
}

const ropeLeft='abcdefgh'.repeat(128),ropeRight='中'.repeat(1024);
function ropeChars(n) { const s=ropeLeft+ropeRight; let r=0; for(let i=0;i<n;i++) r=(r+s.charCodeAt(i&2047))|0; return r; }
function deepRopeChars(n) { let s=''; const chunk='abcdefgh'.repeat(128); const keep=[];for(let i=0;i<24;i++){keep.push(s);s+=chunk;} let r=0; for(let i=0;i<n;i++)r=(r+s.charCodeAt(i&1023))|0; return r; }
function freshRopeChars(n) { let r=0; const a='abcdefgh'.repeat(128),b='中'.repeat(1024); for(let i=0;i<n;i++) {const s=a+(i&7)+b;r=(r+s.charCodeAt(1026))|0;} return r; }
function tinyPush(n) { let r=0;for(let i=0;i<n;i++) {const a=[];a.push(i);r=(r+a[0])|0;}return r; }
function missingChars(n) {const s='abcdefgh';let r=0;for(let i=0;i<n;i++)r=(r+s.charCodeAt())|0;return r;}
function extraSqrt(n) {let r=0;for(let i=0;i<n;i++)r+=Math.sqrt((i&4095)+0.5,0);return r|0;}
for(const f of [ropeChars,deepRopeChars,freshRopeChars,tinyPush,missingChars,extraSqrt]) {const n=f===freshRopeChars||f===tinyPush?262144:1048576;f(16384);const t=performance.now(),v=f(n);print(f.name,performance.now()-t,v);}
