/* Switch and threaded public regexp APIs in one untimed differential test. */
#include "../libregexp.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>
uint8_t *oracle_lre_compile(int *,char *,int,const char *,size_t,int,void *);
int oracle_lre_exec(uint8_t **,const uint8_t *,const uint8_t *,int,int,int,void *);
int oracle_lre_get_alloc_count(const uint8_t *);
typedef struct { unsigned allocations, timeouts; int alloc_budget, timeout_budget, stack_fail; } Hooks;
static unsigned checks, compiled, rejected;
void *lre_realloc(void *opaque,void *ptr,size_t size) {
    Hooks *h=opaque;
    if(!size){free(ptr);return NULL;}
    h->allocations++;
    if(h->alloc_budget>=0 && h->allocations>(unsigned)h->alloc_budget)return NULL;
    return realloc(ptr,size);
}
int lre_check_stack_overflow(void *opaque,size_t size) { (void)size;return ((Hooks *)opaque)->stack_fail; }
int lre_check_timeout(void *opaque) {
    Hooks *h=opaque;h->timeouts++;
    return h->timeout_budget>=0 && h->timeouts>=(unsigned)h->timeout_budget;
}
static void fail(const char *why,const char *pattern,int flags,int type,int index) {
    fprintf(stderr,"regexp differential: %s pattern=%s flags=%x type=%d index=%d\n",why,pattern,flags,type,index);abort();
}
static void execute(const char *pattern,int flags,const uint8_t *off,const uint8_t *on,
                    const void *text,int len,int type,int index,int budget,int timeout) {
    Hooks a={0,0,budget,timeout,0},b=a;
    int n=oracle_lre_get_alloc_count(off);
    uint8_t **x=calloc(n,sizeof(*x)),**y=calloc(n,sizeof(*y));if(!x||!y)abort();
    int expected=oracle_lre_exec(x,off,text,index,len,type,&a);
    int actual=lre_exec(y,on,text,index,len,type,&b);
    if(expected!=actual)fail("return code",pattern,flags,type,index);
    if(a.allocations!=b.allocations||a.timeouts!=b.timeouts)fail("allocation/timeout trace",pattern,flags,type,index);
    for(int i=0;i<n;i++)if(x[i]!=y[i])fail("capture or register slot",pattern,flags,type,index);
    checks++;free(x);free(y);
}
static void one(const char *pattern,int flags,int random_inputs) {
    Hooks a={0,0,-1,-1,0},b=a;char ea[256]={0},eb[256]={0};int na=0,nb=0;
    uint8_t *off=oracle_lre_compile(&na,ea,sizeof(ea),pattern,strlen(pattern),flags,&a);
    uint8_t *on=lre_compile(&nb,eb,sizeof(eb),pattern,strlen(pattern),flags,&b);
    if((off==NULL)!=(on==NULL)||strcmp(ea,eb))fail("compilation status/error",pattern,flags,0,0);
    if(!off){rejected++;return;}
    if(na!=nb||memcmp(off,on,na))fail("compiled bytecode",pattern,flags,0,0);
    compiled++;
    static const char *texts[]={"","a","b","ab","ba","aaaa","aaaaaaaaab","aa!","ababab","123","a\nb","ABC xyz","a_b 12","\r\n","\x80\xff"};
    for(unsigned i=0;i<sizeof(texts)/sizeof(texts[0]);i++) {
        int len=strlen(texts[i]);
        for(int index=0;index<=len;index++) {
            if(random_inputs && index && index!=len)continue;
            execute(pattern,flags,off,on,texts[i],len,0,index,-1,2);
        }
    }
    static const uint16_t wide[][8]={{0},{'a','b',0x2028,'c',0},{0x03a3,0x03c3,0x03c2,0},{0xd83d,0xde00,'a',0},{0xd800,'a',0xdc00,0},{'1','2','\n','A',0},{0x00e9,0x0130,0x017f,0x212a,0}};
    for(unsigned i=0;i<sizeof(wide)/sizeof(wide[0]);i++) {
        int len=0;while(wide[i][len])len++;
        for(int index=0;index<=len;index++)execute(pattern,flags,off,on,wide[i],len,1,index,-1,2);
    }
    free(off);free(on);
}
/* Cross the retry loop's interrupt boundary on each side of the first match. */
static void search_boundaries(void)
{
    static const struct {
        const char *pattern;
        int flags;
        uint8_t fill, match;
    } cases[] = {
        { "Z", 0, 'a', 'Z' }, { "^Z", 0, 'a', 'Z' },
        { "\\s", 0, 'a', 0xa0 }, { "\\S", 0, ' ', 'Z' },
        { "\\u1234", 0, 'a', 'Z' }, { "(z)", LRE_FLAG_IGNORECASE, 'a', 'Z' },
        { "\\b([0-9])", 0, ' ', '9' }, { "\\B(((Z)))", 0, 'a', 'Z' },
        { "((((((Z))))))", 0, 'a', 'Z' }, { "^Z", LRE_FLAG_MULTILINE, '\n', 'Z' },
        { "K", LRE_FLAG_UNICODE | LRE_FLAG_IGNORECASE, 0xe9, 'k' },
    };
    static const int ends[] = { 0, 1, 4999, 5000, 5001, 14999 };
    uint8_t text[15001];
    for (unsigned p = 0; p < sizeof(cases) / sizeof(*cases); p++) {
        Hooks a = {0, 0, -1, -1, 0}, b = a;
        int na, nb, flags = cases[p].flags;
        char ea[256], eb[256];
        const char *pattern = cases[p].pattern;
        uint8_t *off = oracle_lre_compile(&na, ea, sizeof(ea), pattern, strlen(pattern), flags, &a);
        uint8_t *on = lre_compile(&nb, eb, sizeof(eb), pattern, strlen(pattern), flags, &b);
        if (!off || !on || na != nb || memcmp(off, on, na))
            fail("search prefix compilation", pattern, flags, 0, 0);
        for (unsigned i = 0; i < sizeof(ends) / sizeof(*ends); ++i) {
            int end = ends[i];
            memset(text, cases[p].fill, sizeof(text));
            text[end] = cases[p].match;
            for (int timeout = -1; timeout <= 3; ++timeout) {
                execute(pattern, flags, off, on, text, end + 1, 0, 0, -1, timeout);
                execute(pattern, flags, off, on, text, end, 0, end > 0, -1, timeout);
            }
        }
        free(off);
        free(on);
    }
}

int main(void) {
    search_boundaries();
    static const char *patterns[]={"","a","ab","a|b","[a-z]","[^a-z]","[0-9]+","[a-z]*?b",".",".*","^a$","\\bword\\B","\\s+\\S","\\d+\\D","\\w+\\W","a?b*?c+","a{0,3}b{1,2}","(a|ab)+b","(a*)*b","(a)?b\\1","(a)(b)\\2\\1","(?=ab)a","(?!ab)a","a(?<=a)b","(?<!a)b","(?<x>a)\\k<x>","\\u{1f600}","[\\u{10000}-\\u{10ffff}]","[\\p{L}&&[^a-z]]","[\\p{L}--[A-Z]]","\\p{Script=Greek}+","\\uD800","[a-zA-Z_][a-zA-Z_0-9]*","(a|b)(?:a|b){0,3}$","[","(?","a{2,1}","\\u{"};
    static const int flags[]={0,LRE_FLAG_IGNORECASE,LRE_FLAG_MULTILINE|LRE_FLAG_DOTALL,LRE_FLAG_UNICODE,LRE_FLAG_UNICODE|LRE_FLAG_IGNORECASE,LRE_FLAG_UNICODE_SETS|LRE_FLAG_IGNORECASE,LRE_FLAG_STICKY};
    for(unsigned p=0;p<sizeof(patterns)/sizeof(patterns[0]);p++)for(unsigned f=0;f<sizeof(flags)/sizeof(flags[0]);f++)one(patterns[p],flags[f],0);
    uint32_t random=12345;const char *atoms[]={"a","b","[a-z]","[0-9]",".","\\w","\\s","(?:a|b)","(?:ab)?"};const char *quant[]={"","?","+","*","{0,3}"};
    for(int i=0;i<1200;i++) {
        char pattern[256]={0};
        random=random*1664525u+1013904223u;unsigned count=1+(random>>28)%4;
        for(unsigned j=0;j<count;j++) {
            random=random*1664525u+1013904223u;strcat(pattern,atoms[(random>>16)%9]);
            random=random*1664525u+1013904223u;strcat(pattern,quant[(random>>16)%5]);
        }
        one(pattern,flags[i%7],1);
    }
    /* Backtracking stack growth, injected allocation failures and timeout
       budgets must have the same externally observable call trace. */
    const char *pattern="(a+)+b";char text[258];memset(text,'a',256);text[256]='!';text[257]=0;
    Hooks a={0,0,-1,-1,0},b=a;int na,nb;char ea[256],eb[256];
    uint8_t *off=oracle_lre_compile(&na,ea,sizeof(ea),pattern,strlen(pattern),0,&a),*on=lre_compile(&nb,eb,sizeof(eb),pattern,strlen(pattern),0,&b);if(!off||!on)abort();
    for(int budget=-1;budget<5;budget++)execute(pattern,0,off,on,text,257,0,0,budget,1);
    free(off);free(on);
    printf("regexp differential: %u executions, %u identical compilations, %u identical rejections passed\n",checks,compiled,rejected);return 0;
}
