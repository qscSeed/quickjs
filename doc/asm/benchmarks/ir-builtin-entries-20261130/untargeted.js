
function otherNative(n) { let s=0; for(let i=0;i<n;i++) s=(s+Math.abs((i&127)-63))|0; return s; }
function bump(i) { return i+1; }
function jsCalls(n) { let s=0; for(let i=0;i<n;i++) s=(s+bump(i))|0; return s; }
for(const f of [otherNative,jsCalls]) { f(65536); let t=Date.now(),v=f(8388608); print(f.name,Date.now()-t,v); }
