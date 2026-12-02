#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <unistd.h>
#include <libproc.h>
#include <sys/resource.h>
static struct rusage_info_v4 first, start;
static struct rusage_info_v4 snapshot(void) {
    struct rusage_info_v4 r={0};
    if(proc_pid_rusage(getpid(),RUSAGE_INFO_V4,(rusage_info_t *)&r)||!r.ri_instructions||!r.ri_cycles)abort();
    return r;
}
__attribute__((constructor)) static void init(void){first=snapshot();}
void qjs_ic_work_checkpoint(void){start=snapshot();}
static void emit(const char *phase,struct rusage_info_v4 a,struct rusage_info_v4 b){
    fprintf(stderr,"PHASE {\"phase\":\"%s\",\"instructions\":%llu,\"cycles\":%llu,\"user_time_raw\":%llu,\"system_time_raw\":%llu,\"footprint_end\":%llu}\n",phase,(unsigned long long)(b.ri_instructions-a.ri_instructions),(unsigned long long)(b.ri_cycles-a.ri_cycles),(unsigned long long)(b.ri_user_time-a.ri_user_time),(unsigned long long)(b.ri_system_time-a.ri_system_time),(unsigned long long)b.ri_phys_footprint);
}
void qjs_ic_work_dump(void){struct rusage_info_v4 end=snapshot();emit("setup",first,start);emit("suite",start,end);}
