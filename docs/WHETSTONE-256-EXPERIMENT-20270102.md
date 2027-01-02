# Whetstone 256-worker research candidate

**Experimental; not validated at 256 threads and not approved for live play.** This branch builds on the combined terminal-guard candidate. Riposte remains the reference.

The implementation widens the search-worker, continuation-history, accumulator and refresh-cache capacities to support up to 256 search threads. The UCI `Threads` option still selects the requested count; it is not an automatic clock- or position-based policy. Helpers are held in a persistent worker pool and reused between searches. Increasing the requested size rebuilds the pool between searches; reducing it leaves excess helpers sleeping until process exit. A pool startup failure falls back to the main search thread, so actual worker counts must be verified.

Refresh caches use per-network generations and lazily allocated per-worker anonymous pages. This avoids touching every potential worker's cache when loading a network and resolves the Linux x86-64 link failure encountered with the larger static arrays. Allocation refusal selects the existing uncached neural rebuild path. Ownership and network-reload behavior still need broad stress testing.

On Pi 2, this exact source passed 109 Mach tests, a repeated worker start/stop/resize test from 1 through 33 threads, and nine one-thread fixed-node comparisons with the frozen combined candidate. It matched again after loading a different synthetic network and then D70. The Linux x86-64 cross-build linked, but has not been executed. The Pi test is oversubscribed at 33 workers and is not a 256-core scaling test.

A *previous* persistent-worker prototype with a static cache used a randomized 16-pair depth-1 startup screen on the same four-core Pi: the medians at 16 requested threads were approximately 66 ms for per-search thread creation and 11 ms for persistent workers. That setup oversubscribed the Pi and is not a target-server speed or Elo estimate. The final dynamic-cache build has not been benchmarked under those conditions.

The exact source and checksums are in the experiment archive. Do not use this branch for the live bot until native target-host startup, D70 loading, UCI and terminal regressions, repeated 256-worker start/stop/resize and failure-path tests, memory and resource checks, scaling by wall time, and paired clock matches establish it is safe and worthwhile. A RunPod placement filter for 256 host vCPUs does not guarantee the pod receives 256 vCPUs; verify the allocation.
