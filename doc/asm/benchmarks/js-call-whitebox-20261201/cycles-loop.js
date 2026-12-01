function bump(i) { return i+1; }
function jsCalls(n) { let s=0; for(let i=0;i<n;i++) s=(s+bump(i))|0; return s; }
jsCalls(262144);
const pid=os.getpid();
os.kill(pid,os.SIGSTOP);
const begin=performance.now();
const crc=jsCalls(8388608);
const ms=performance.now()-begin;
os.kill(pid,os.SIGSTOP);
print(JSON.stringify({crc,ms}));
