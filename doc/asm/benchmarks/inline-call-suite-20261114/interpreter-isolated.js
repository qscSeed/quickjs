/*
 * Source-level integration tests for the C and assembly interpreters.
 * Run the same file with each interpreter and compare its deterministic output.
 * These tests exercise language interactions, not exhaustive opcode coverage.
 * The module marker makes asynchronous failures propagate through top-level await.
 */
export {};

let assertion_count = 0;
let test_count = 0;

function assert(actual, expected, message)
{
    assertion_count++;
    if (!Object.is(actual, expected))
        throw Error((message || "assertion") + ": got " + String(actual) +
                    ", expected " + String(expected));
}

function assert_throws(fn, expected)
{
    let thrown = false;
    try {
        fn();
    } catch (e) {
        thrown = true;
        assert(e, expected, "exception identity");
    }
    assert(thrown, true, "expected an exception");
}

function assert_result(result, value, done)
{
    assert(result.value, value, "iterator value");
    assert(result.done, done, "iterator done");
}

function test_branches()
{
    function choose(a, b) {
        if (a)
            return b ? 11 : 12;
        return b ? 21 : 22;
    }
    assert(choose(true, true), 11);
    assert(choose(true, false), 12);
    assert(choose(false, true), 21);
    assert(choose(false, false), 22);
    assert((0 || 9) && 7, 7);
    assert(null ?? 8, 8);
    assert(0 ?? 8, 0);
    assert(({ child: { value: 6 } }).child?.value, 6);
    assert(({ child: null }).child?.value, undefined);

    /* Different source sizes stress short and large branch displacements.
       Exact encoded branch forms are covered by the raw-bytecode harness. */
    for (const count of [1, 32, 12000]) {
        const padding = "n++;".repeat(count);
        const forward = Function("flag", "let n = 0; if (flag) {" +
                                 padding + "} else { n = -7; } return n;");
        const backward = Function("times", "let n = 0; while (times-- > 0) {" +
                                  padding + "} return n;");
        assert(forward(true), count, "forward taken " + count);
        assert(forward(false), -7, "forward skipped " + count);
        assert(backward(0), 0, "loop skipped " + count);
        assert(backward(2), count * 2, "backward branch " + count);
    }
}

function test_loops_and_switch()
{
    const trace = [];
    outer: for (let i = 0; i < 4; i++) {
        for (let j = 0; j < 3; j++) {
            try {
                if (j === 1)
                    continue outer;
                if (i === 2)
                    break outer;
                trace.push(i + ":" + j);
            } finally {
                trace.push("f" + i + j);
            }
        }
    }
    assert(trace.join(","), "0:0,f00,f01,1:0,f10,f11,f20");
    let n = 0, sum = 0;
    do {
        sum += ++n;
    } while (n < 5);
    assert(sum, 15);
    const keys = [];
    const object = Object.create({ inherited: 3 });
    object.first = 1;
    object.second = 2;
    for (const key in object)
        keys.push(key);
    assert(keys.join(","), "first,second,inherited");
    function select(value) {
        switch (value) {
        case 0: return "zero";
        case 1: return "one";
        case "x": return "letter";
        default: return "other";
        }
    }
    assert([0, 1, "x", 2].map(select).join(","), "zero,one,letter,other");
}

function test_exception_completion()
{
    const trace = [];
    const marker = {};
    function run(mode) {
        try {
            try {
                trace.push("body");
                if (mode === 0)
                    return 10;
                throw marker;
            } catch (e) {
                assert(e, marker);
                trace.push("catch");
                if (mode === 1)
                    return 20;
                throw e;
            } finally {
                trace.push("inner");
                if (mode === 3)
                    return 30;
            }
        } finally {
            trace.push("outer");
        }
    }
    assert(run(0), 10);
    assert(run(1), 20);
    assert_throws(() => run(2), marker);
    assert(run(3), 30);
    assert(trace.join(","),
           "body,inner,outer,body,catch,inner,outer,body,catch,inner,outer,body,catch,inner,outer");
    const replacement = {};
    assert_throws(() => {
        try { throw marker; } finally { throw replacement; }
    }, replacement);
}

function test_with_and_unscopables()
{
    /* Function construction supplies sloppy code even though this file is a module. */
    const object = {
        visible: 3,
        hidden: 99,
        removable: true,
        method() { return this.visible; },
        Constructor: function(value) { this.value = value; },
        [Symbol.unscopables]: { hidden: true }
    };
    const run = Function("object", `
        var hidden = 11;
        var result;
        with (object) {
            visible += hidden;
            result = [visible, hidden, method(),
                      new Constructor(17).value,
                      delete removable, typeof no_such_binding];
        }
        return result.join(",");
    `);
    assert(run(object), "14,11,14,17,true,undefined");
    assert(object.hidden, 99);
    assert(object.visible, 14);
    assert("removable" in object, false);
    object[Symbol.unscopables].hidden = false;
    assert(Function("object", "with(object) return hidden;")(object), 99);

    const log = [];
    const proxy = new Proxy({ x: 5 }, {
        has(target, key) {
            if (key === "x") log.push("has");
            return Reflect.has(target, key);
        },
        get(target, key, receiver) {
            if (key === "x") log.push("get");
            return Reflect.get(target, key, receiver);
        }
    });
    assert(Function("object", "with(object) return x;")(proxy), 5);
    assert(log[0], "has");
    assert(log[log.length - 1], "get");
    assert(log.filter(entry => entry === "get").length, 1);
}

function test_closures()
{
    const callbacks = [];
    for (let i = 0; i < 4; i++)
        callbacks.push(() => ++i);
    assert(callbacks.map(fn => fn()).join(","), "1,2,3,4");
    assert(callbacks.map(fn => fn()).join(","), "2,3,4,5");
    function counter(value) {
        return [delta => value += delta, () => value];
    }
    const [add, read] = counter(7);
    assert(add(5), 12);
    assert(read(), 12);
    let captured;
    try {
        throw 19;
    } catch (error) {
        captured = () => error;
    }
    assert(captured(), 19);
    function evaluate(value) {
        eval("value += 4");
        return () => value;
    }
    assert(evaluate(8)(), 12);
}

function test_recursion_and_native_callbacks()
{
    function factorial(n) {
        return n < 2 ? 1 : n * factorial(n - 1);
    }
    assert(factorial(8), 40320);
    function nested(n) {
        if (!n)
            return 1;
        return [n].map(value => value + nested(value - 1))[0];
    }
    assert(nested(40), 821);
    const state = { offset: 4 };
    assert([1, 2, 3].map(function(value) {
        return value + this.offset;
    }, state).join(","), "5,6,7");
    assert([9, 2, 7, 1].sort((a, b) => a - b).join(","), "1,2,7,9");
    assert(JSON.stringify({ a: 2, b: 3 }, (key, value) =>
                          typeof value === "number" ? value * 3 : value),
           '{"a":6,"b":9}');
    const marker = {};
    assert_throws(() => [1, 2, 3].map(value => {
        if (value === 2)
            throw marker;
        return value;
    }), marker);
    function variadic(first, ...rest) { return first + rest.join(""); }
    assert(variadic.call(null, "a", "b", "c"), "abc");
    assert(variadic.apply(null, ["d", "e", "f"]), "def");
    assert(variadic.bind(null, "g")("h", "i"), "ghi");
}

function test_classes_and_proxies()
{
    class Base {
        constructor(value) { this.value = value; }
        get doubled() { return this.value * 2; }
        method(extra) { return this.value + extra; }
    }
    class Derived extends Base {
        #extra = 3;
        static total = 5;
        constructor(value) { super(value); this.value++; }
        method(extra) { return super.method(extra) + this.#extra; }
        readPrivate() { return this.#extra; }
        static make(value) { return new this(value); }
    }
    const object = Derived.make(7);
    assert(object.doubled, 16);
    assert(object.method(2), 13);
    assert(object.readPrivate(), 3);
    assert(object instanceof Base, true);
    assert(Derived.total, 5);
    const log = [];
    const proxy = new Proxy(object, {
        get(target, key, receiver) {
            if (key === "value") log.push("get");
            return Reflect.get(target, key, receiver);
        },
        set(target, key, value, receiver) {
            if (key === "value") log.push("set");
            return Reflect.set(target, key, value, receiver);
        }
    });
    proxy.value += 4;
    assert(proxy.doubled, 24);
    assert(log.join(","), "get,set,get");
    const callable = new Proxy(function(a, b) { return a + b; }, {
        apply(target, receiver, args) { return Reflect.apply(target, receiver, args) * 2; },
        construct(target, args) { return { sum: args[0] + args[1] }; }
    });
    assert(callable(3, 4), 14);
    assert(new callable(3, 4).sum, 7);
}

function test_destructuring_and_spread()
{
    const [first, , third = 9, ...tail] = [1, 2, undefined, 4, 5];
    assert(first, 1);
    assert(third, 9);
    assert(tail.join(","), "4,5");
    const symbol = Symbol("key");
    const { a, ...rest } = { a: 2, b: 3, [symbol]: 4 };
    assert(a, 2);
    assert(rest.b, 3);
    assert(rest[symbol], 4);
    const spread = { ...rest, b: 7 };
    assert(spread.b, 7);
    assert(spread[symbol], 4);
    function sum(a, b, c) { return a + b + c; }
    assert(sum(...[2, 3, 4]), 9);
    let target = {};
    [target.x, target.y] = [5, 6];
    assert(target.x + target.y, 11);
}

function test_generator_next_throw_return()
{
    const trace = [];
    function* generate() {
        try {
            const input = yield 1;
            yield input + 1;
        } catch (error) {
            trace.push("catch:" + error);
            yield 9;
        } finally {
            trace.push("finally");
            yield 10;
        }
        return 11;
    }
    let iterator = generate();
    assert_result(iterator.next(), 1, false);
    assert_result(iterator.next(4), 5, false);
    assert_result(iterator.next(), 10, false);
    assert_result(iterator.next(), 11, true);
    assert_result(iterator.next(), undefined, true);
    assert(trace.join(","), "finally");

    trace.length = 0;
    iterator = generate();
    assert_result(iterator.next(), 1, false);
    assert_result(iterator.throw("sent"), 9, false);
    assert_result(iterator.next(), 10, false);
    assert_result(iterator.next(), 11, true);
    assert(trace.join(","), "catch:sent,finally");

    trace.length = 0;
    iterator = generate();
    assert_result(iterator.next(), 1, false);
    assert_result(iterator.return(77), 10, false);
    assert_result(iterator.next(), 77, true);
    assert(trace.join(","), "finally");
    const marker = {};
    assert_throws(() => iterator.throw(marker), marker);
    assert_result(generate().return(88), 88, true);
}

function test_generator_delegation()
{
    const trace = [];
    function* inner() {
        try {
            yield 2;
            yield 3;
            return 4;
        } finally {
            trace.push("inner");
        }
    }
    function* outer() {
        try {
            const result = yield* inner();
            yield result + 1;
        } finally {
            trace.push("outer");
        }
    }
    assert([...outer()].join(","), "2,3,5");
    assert(trace.join(","), "inner,outer");
    trace.length = 0;
    let iterator = outer();
    assert_result(iterator.next(), 2, false);
    assert_result(iterator.return(9), 9, true);
    assert(trace.join(","), "inner,outer");
    trace.length = 0;
    iterator = outer();
    iterator.next();
    const marker = {};
    assert_throws(() => iterator.throw(marker), marker);
    assert(trace.join(","), "inner,outer");
}

function test_iterator_close_and_nested_exceptions()
{
    function iterable(log, close_error) {
        let value = 0;
        return {
            [Symbol.iterator]() { return this; },
            next() { log.push("next"); return { value: ++value, done: false }; },
            return() {
                log.push("close");
                if (close_error)
                    throw close_error;
                return { done: true };
            }
        };
    }
    let log = [];
    for (const value of iterable(log)) {
        assert(value, 1);
        break;
    }
    assert(log.join(","), "next,close");
    log = [];
    const [value] = iterable(log);
    assert(value, 1);
    assert(log.join(","), "next,close");
    const body_error = {}, close_error = {};
    log = [];
    assert_throws(() => {
        for (const value of iterable(log, close_error)) {
            try {
                throw body_error;
            } finally {
                log.push("finally");
            }
        }
    }, body_error);
    assert(log.join(","), "next,finally,close");
    log = [];
    assert_throws(() => {
        for (const value of iterable(log, close_error))
            break;
    }, close_error);
    assert(log.join(","), "next,close");
    const nested = [];
    function* sequence(name) {
        try { yield 1; yield 2; } finally { nested.push(name); }
    }
    assert_throws(() => {
        for (const a of sequence("outer")) {
            for (const b of sequence("inner"))
                throw body_error;
        }
    }, body_error);
    assert(nested.join(","), "inner,outer");
}

function test_bigint()
{
    const large = 1n << 100n;
    assert((large + 17n) - large, 17n);
    assert((large * 9n) / 3n, large * 3n);
    assert((large + 23n) % 10n, 9n);
    assert((-17n) / 5n, -3n);
    assert((-17n) % 5n, -2n);
    assert(3n ** 20n, 3486784401n);
    assert(((large | 7n) ^ 3n) & 15n, 4n);
    assert(~0n, -1n);
    assert(large > 1000000, true);
    assert(17n == 17, true);
    assert(17n === 17, false);
    let value = 9n;
    assert(value++, 9n);
    assert(--value, 9n);
    let threw = false;
    try { value + 1; } catch (e) { threw = e instanceof TypeError; }
    assert(threw, true, "mixed BigInt arithmetic");
}

async function test_async_await()
{
    const trace = [];
    const marker = {};
    async function work() {
        try {
            trace.push("start");
            const value = await Promise.resolve(5);
            trace.push("value:" + value);
            await Promise.reject(marker);
        } catch (e) {
            assert(e, marker);
            trace.push("catch");
            return await { then(resolve) { trace.push("thenable"); resolve(12); } };
        } finally {
            await Promise.resolve();
            trace.push("finally");
        }
    }
    const promise = work();
    trace.push("caller");
    assert(await promise, 12);
    assert(trace.join(","), "start,caller,value:5,catch,thenable,finally");
    assert((await Promise.all([1, Promise.resolve(2), 3])).join(","), "1,2,3");
    async function recursive(n) {
        return n ? 1 + await recursive(n - 1) : 0;
    }
    assert(await recursive(20), 20);
}

async function test_async_generator_throw_return()
{
    const trace = [];
    async function* generate() {
        try {
            const value = yield await Promise.resolve(3);
            yield value + 1;
        } catch (e) {
            trace.push("catch:" + e);
            yield await Promise.resolve(8);
        } finally {
            await Promise.resolve();
            trace.push("finally");
        }
        return 9;
    }
    let iterator = generate();
    assert_result(await iterator.next(), 3, false);
    assert_result(await iterator.next(4), 5, false);
    assert_result(await iterator.next(), 9, true);
    assert(trace.join(","), "finally");
    trace.length = 0;
    iterator = generate();
    assert_result(await iterator.next(), 3, false);
    assert_result(await iterator.throw("sent"), 8, false);
    assert_result(await iterator.next(), 9, true);
    assert(trace.join(","), "catch:sent,finally");
    trace.length = 0;
    iterator = generate();
    assert_result(await iterator.next(), 3, false);
    assert_result(await iterator.return(Promise.resolve(27)), 27, true);
    assert(trace.join(","), "finally");
    assert_result(await iterator.next(), undefined, true);
}

async function test_for_await()
{
    const values = [];
    for await (const value of [Promise.resolve(1), 2, Promise.resolve(3)])
        values.push(value);
    assert(values.join(","), "1,2,3");
    const trace = [];
    function iterable(close_error) {
        let next = 0;
        return {
            [Symbol.asyncIterator]() { return this; },
            async next() {
                trace.push("next");
                return { value: ++next, done: false };
            },
            async return() {
                trace.push("close-start");
                await Promise.resolve();
                trace.push("close-end");
                if (close_error)
                    throw close_error;
                return { done: true };
            }
        };
    }
    for await (const value of iterable()) {
        assert(value, 1);
        break;
    }
    trace.push("after");
    assert(trace.join(","), "next,close-start,close-end,after");
    const body_error = {}, close_error = {};
    trace.length = 0;
    let caught;
    try {
        for await (const value of iterable()) {
            try { throw body_error; } finally { trace.push("body-finally"); }
        }
    } catch (e) {
        caught = e;
    }
    assert(caught, body_error);
    await Promise.resolve();
    assert(trace.join(","), "next,body-finally,close-start,close-end");
    trace.length = 0;
    caught = undefined;
    try {
        for await (const value of iterable(close_error))
            break;
    } catch (e) {
        caught = e;
    }
    assert(caught, close_error);
    assert(trace.join(","), "next,close-start,close-end");
    const closed = [];
    async function* stream() {
        try { yield 4; yield 5; } finally { closed.push("closed"); }
    }
    for await (const value of stream()) {
        assert(value, 4);
        break;
    }
    assert(closed.join(","), "closed");
}

const tests = [
    test_branches,
    test_loops_and_switch,
    test_exception_completion,
    test_with_and_unscopables,
    test_closures,
    test_recursion_and_native_callbacks,
    test_classes_and_proxies,
    test_destructuring_and_spread,
    test_generator_next_throw_return,
    test_generator_delegation,
    test_iterator_close_and_nested_exceptions,
    test_bigint,
    test_async_await,
    test_async_generator_throw_return,
    test_for_await,
];

for (const test of tests) {
    if (scriptArgs[1] !== test.name) continue;
    await test();
    test_count++;
    console.log("ok " + test.name);
}
console.log("asm interpreter integration: " + test_count +
            " tests, " + assertion_count + " assertions passed");
