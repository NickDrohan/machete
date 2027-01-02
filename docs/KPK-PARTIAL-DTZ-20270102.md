# Isolated Riposte K+P root fallback fix

2027-01-02. Offline diagnostic candidate only. No bot deployment.

Base: Machete 0.7.4 Riposte source efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b.
D70 SHA-256 a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63.

The release skips its K+P root fallback whenever any DTZ table is loaded.
With KQvK WDL/DTZ only, the K+P root probe fails, yet the fallback is skipped.
At a one-node limit, both color-mirrored fixtures chose a stalemating queen
promotion; without tables, the existing fallback selected the winning rook
promotion. Independent python-chess WDL checks covered every legal child
using the pinned local three-man fixtures. At 10,000 requested nodes both
builds selected the rook, but searches stopped early after finding mate.

The patch tracks whether root DTZ probing succeeded, invoking pawn_root only
when there was no successful root result and no explicit searchmoves. AGY
reviewed the branch semantics. Successful root probes that return all legal
moves remain authoritative; explicit searchmoves are preserved.

Pi 2 ARM64: all 108 existing Mach tests passed. test_fix.py also checked the
two mirrored roots with no tables, unrelated tables and full small-table
fixtures; valid root probes with strict subsets and with all legal moves;
explicit searchmoves; position and direct evaluation before and after
probing; one- and four-thread legal-output smokes; and an unaffected D70
middlegame fixed-node trace. No timed strength test was run. These tests do
not establish general 50-move or repetition correctness.

The artifacts below are not included in this Git branch. They are retained in the private local experiment archive at `E:/machete/experiments/kpk-root-fix-isolated-20270102/`.

Artifacts:
- kpk-root-fallback.patch: passes git apply --check against the base.
- apply_fix.py and search-fixed.mach: exact-source guard and tested source.
- machete-kpk-fix-linux-aarch64: tested binary.
- machete-kpk-fix-linux-x86_64: cross-built binary, NOT yet executed.
- pi2-validate.log and pi2-test-result.json: full test/build record.
- oracle/: the exact local fixture files with identities pinned in test_fix.py
  through the earlier isolated regression module. These hashes identify the
  files but do not establish independently authenticated table provenance.
- Original bug reproduction and independent WDL results:
  The isolated diagnostic archive contains the full result.

SHA-256:
a16565dd3b4b0b7a349d5e292925fcae8777c63f95d4ef0b875a62bb8b15f7af  machete-kpk-fix-linux-aarch64
b210b856537c84e86444272bd90ec8b6a5d59ae6cd637df0300a88e2aae1649e  machete-kpk-fix-linux-x86_64
a50d4295a8579414dea2a8934f28f01677e3ae6abd2c1946035bdf326d4a6774  search-fixed.mach
5793c80a29276c8ac5b21de72b46ee678d8c3582a709010925ad31ed718f7314  pi2-test-result.json
96fa0a5124d1cfbfd9ddb913d1b8a0a37ab79c869563046489ef435483d0a0e8  pi2-validate.log
1b66634f36ef39cf29515e72eba0206ab502b276a89f01c07315d494c01fe044  cross-x86.log

Next, run x86-64 D70 load, UCI and tablebase regressions on an isolated
compatible host, then compare clocks and fresh paired games before promotion.


## Darwin x86-64 functional validation

The exact tagged baseline and candidate were rebuilt with the same pinned dependencies and ran on an isolated Intel Mac with D70. They matched normalized 50,000-requested-node startpos and middlegame traces. The candidate passed the mirrored partial-DTZ cases, successful strict-subset and all-legal root probes, explicit searchmoves, board/evaluation restoration, and one- and four-thread legal/WDL checks. Instrumentation confirmed a successful all-legal DTZ root is authoritative and a failed partial-DTZ root invokes the pawn fallback. Variable OS load makes these functional checks only. Darwin x86-64 candidate SHA-256 is `4accdae40a36034d861c368299636c44120419d6419f06515f53676915b26622`. The separately cross-built Linux x86-64 binary has not been executed on Linux. No speed or Elo claim follows.
