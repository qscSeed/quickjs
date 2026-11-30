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
    const begin = Date.now();
    const sum = f(2097152);
    print(f.name, Date.now()-begin, sum);
}
