// Original Crypto functions, compiled before timing. Freeze the pool before
// crypto.js initializes it, then use equal warmup and work in each process.
std.loadScript('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/octane/base.js');
BenchmarkSuite.ResetRNG();
std.loadScript('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/octane/crypto.js');
function encryptLoop(n) { for (let i=0;i<n;i++) encrypt(); }
function decryptLoop(n) { for (let i=0;i<n;i++) decrypt(); }
const phase=scriptArgs[1], n=+scriptArgs[2];
if (phase !== 'Encrypt' && phase !== 'Decrypt') throw Error('phase');
encrypt();
const loop=phase==='Encrypt'?encryptLoop:decryptLoop;
loop(phase==='Encrypt'?16:2);
const pid=os.getpid();
os.kill(pid,os.SIGSTOP);
const begin=performance.now();
loop(n);
const elapsed=performance.now()-begin;
os.kill(pid,os.SIGSTOP);
print(JSON.stringify({phase,n,ms:elapsed,cipher:encrypted}));
