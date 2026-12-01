function check(value) { if (value.a !== 3 || value.b !== 4 || value.x !== undefined) throw Error("bad rest"); }
const source = {a:3, b:4}; Object.defineProperty(source, 'x', {value:4});
class C { static *method({...rest}) { check(rest); } }
C.method(source).next();
print('rest passed');
