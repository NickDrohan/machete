# Whetstone high-core lifecycle probe · 2 January 2027

An isolated native Linux build from source commit `bdddf7b1126caf1633be9e5230463ea926bf87e5` passed 110 Mach tests. The binary SHA-256 was `9883e63edfd5f10712c23ce012f166aef491bd336f2c84b88241445a546364e1`; its compiler was the official installed Mach 8.31.3, SHA-256 `d558dc4bdc5bc68c32d6bee03e93b689373c1948a85b4415fad1e3e9280bcd51`. The D70 network SHA-256 was `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`.

RunPod pod `5my470qcxgd0vg` reported eight H100s, 256 vCPUs, AMD EPYC 9554 and a 256-CPU affinity mask. Its cgroup v1 quota was **217.6 CPU-equivalents**. The GPUs were unused by the engine. The quota prevents characterizing this as an unthrottled 256-CPU machine.

One process ran infinite-search/stop cycles on start position at requested counts 1, 8, 32, 64, 128, 256, 256, 32 and 1. At both 256-worker stages it had 257 process threads including the UCI thread, and returned `bestmove` after stop. In the two roughly two-second 256-worker samples the process used 301.12 and 345.48 CPU-seconds, respectively. In subsequent 32- and 1-worker samples it used 63.98 and 2.00 CPU-seconds over roughly two seconds, while retaining sleeping worker threads. It then exited cleanly.

These are lifecycle and resource-use observations on one position, with a warm shared table and a CPU quota. They do not establish that 256 threads improve decision quality, sustained throughput, time management, or Elo. Node counts are engine-reported and helper counters are not an independently synchronized accounting. A separate 3+2 comparison is underway; no result is implied here.

The provider stop was set for 16:21:20 UTC. Retain the detailed probe logs and match records before stopping or changing the pod. Do not deploy based solely on this probe.
