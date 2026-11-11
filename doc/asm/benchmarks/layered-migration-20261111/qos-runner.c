/* Diagnostic harness only. The complete existing Octane bytecode runner is
 * reused unchanged; all workload and engine code stays in its frozen library.
 * Compare inherited/requested QoS with the SAME executable via environment. */
#define main octane_bytecode_main
#include "../../../../tools/octane-bytecode.c"
#undef main
#include <pthread.h>
#include <pthread/qos.h>

int main(int argc, char **argv)
{
    qos_class_t inherited = QOS_CLASS_UNSPECIFIED;
    if (pthread_get_qos_class_np(pthread_self(), &inherited, NULL)) return 2;
    const char *policy = getenv("QJS_BENCH_QOS");
    if (policy && !strcmp(policy, "initiated")) {
        int status = pthread_set_qos_class_self_np(QOS_CLASS_USER_INITIATED, 0);
        if (status) {
            fprintf(stderr, "cannot request benchmark QoS: %d\n", status);
            return 2;
        }
    }
    qos_class_t requested = QOS_CLASS_UNSPECIFIED;
    if (pthread_get_qos_class_np(pthread_self(), &requested, NULL)) return 2;
    fprintf(stderr, "benchmark_qos inherited=%u requested=%u policy=%s\n",
            (unsigned)inherited, (unsigned)requested, policy ? policy : "inherited");
    if (policy && !strcmp(policy, "initiated") && requested != QOS_CLASS_USER_INITIATED)
        return 2;
    return octane_bytecode_main(argc, argv);
}
