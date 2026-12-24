/* Samples the program counter of the engine it is loaded into, about 200 times a second of CPU, and writes
   "offset count" lines to $PCS_OUT on SIGUSR1. macOS, no privileges:
     clang -O2 -dynamiclib -o sample_pc.dylib sample_pc.c */
#include <signal.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <mach-o/dyld.h>
#include <sys/time.h>
#include <sys/ucontext.h>

#define SPAN (1 << 20)
static _Atomic unsigned hits[SPAN], other;
static uintptr_t base;

static void tick(int sig, siginfo_t *info, void *ctx) {
    uintptr_t at = ((ucontext_t *)ctx)->uc_mcontext->__ss.__rip - base;
    if (at < SPAN) hits[at]++;
    else other++;
}

static void dump(int sig) {
    struct itimerval off = {{0, 0}, {0, 0}};
    setitimer(ITIMER_PROF, &off, 0);
    FILE *f = fopen(getenv("PCS_OUT"), "w");
    for (long k = 0; k < SPAN; k++)
        if (hits[k]) fprintf(f, "%lx %u\n", k, hits[k]);
    fprintf(f, "other %u\n", other);
    fclose(f);
}

__attribute__((constructor)) static void begin(void) {
    if (!getenv("PCS_OUT")) return;
    base = (uintptr_t)_dyld_get_image_header(0);
    struct sigaction a;
    memset(&a, 0, sizeof a);
    a.sa_sigaction = tick;
    a.sa_flags = SA_SIGINFO | SA_RESTART;
    sigaction(SIGPROF, &a, 0);
    signal(SIGUSR1, dump);
    struct itimerval t = {{0, 997}, {0, 997}};
    setitimer(ITIMER_PROF, &t, 0);
}
