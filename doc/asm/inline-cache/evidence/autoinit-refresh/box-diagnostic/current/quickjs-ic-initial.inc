static uint64_t diagnostic_initial_hit, diagnostic_initial_miss, diagnostic_initial_evict;
/* Best-effort canonical identities for published, empty, ordinary layouts.
 * This is weak metadata, not an owned/pinned initial JSShape. The same live
 * prototype can recreate the same empty layout after its previous shape dies.
 * No token may be used by another prototype object, including address reuse. */
static uint32_t js_ic_initial_hash(JSObject *proto)
{
    return get_shape_hash(shape_initial_hash(proto), JS_IC_INITIAL_SET_BITS);
}

static uint64_t js_ic_initial_identity(JSRuntime *rt, JSObject *proto,
                                       uint64_t fresh_identity)
{
    JSICInitialCache *cache = rt->ic_initial;
    JSICInitialEntry *entries;
    unsigned bucket, empty = JS_IC_INITIAL_WAYS;

    if (!fresh_identity || cache == &js_ic_disabled_initial)
        return fresh_identity;
    if (!cache) {
        cache = js_mallocz_rt(rt, sizeof(*cache));
        if (!cache) {
            rt->ic_initial = &js_ic_disabled_initial;
            return fresh_identity;
        }
        rt->ic_initial = cache;
    }
    bucket = js_ic_initial_hash(proto);
    entries = cache->entries[bucket];
    for (unsigned i = 0; i < JS_IC_INITIAL_WAYS; i++) {
        if (entries[i].identity && entries[i].proto == proto) {
            diagnostic_initial_hit++;return entries[i].identity;
        }
        if (!entries[i].identity && empty == JS_IC_INITIAL_WAYS)
            empty = i;
    }
    diagnostic_initial_miss++;
    if (empty == JS_IC_INITIAL_WAYS) {
        diagnostic_initial_evict++;
        empty = cache->victim[bucket];
        cache->victim[bucket] = (empty + 1) % JS_IC_INITIAL_WAYS;
    }
    if (entries[empty].identity && entries[empty].proto)
        entries[empty].proto->ic_initial_key = FALSE;
    entries[empty].proto = proto;
    entries[empty].identity = fresh_identity;
    if (proto)
        proto->ic_initial_key = TRUE;
    return fresh_identity;
}

static void js_ic_initial_forget(JSRuntime *rt, JSObject *proto)
{
    JSICInitialCache *cache = rt->ic_initial;
    proto->ic_initial_key = FALSE;
    if (cache && cache != &js_ic_disabled_initial) {
        JSICInitialEntry *entries = cache->entries[js_ic_initial_hash(proto)];
        for (unsigned i = 0; i < JS_IC_INITIAL_WAYS; i++) {
            if (entries[i].identity && entries[i].proto == proto) {
                entries[i].proto = NULL;
                entries[i].identity = 0;
            }
        }
    }
}

static void js_ic_initial_free(JSRuntime *rt)
{
    JSICInitialCache *cache = rt->ic_initial;
    /* C finalizers can allocate objects during teardown. Never recreate the
     * optional registry after its ownership has been released. */
    rt->ic_initial = &js_ic_disabled_initial;
    if (cache && cache != &js_ic_disabled_initial) {
        for (unsigned b = 0; b < (1U << JS_IC_INITIAL_SET_BITS); b++) {
            for (unsigned i = 0; i < JS_IC_INITIAL_WAYS; i++) {
                JSICInitialEntry *entry = &cache->entries[b][i];
                if (entry->identity && entry->proto)
                    entry->proto->ic_initial_key = FALSE;
            }
        }
        js_free_rt(rt, cache);
    }
}
