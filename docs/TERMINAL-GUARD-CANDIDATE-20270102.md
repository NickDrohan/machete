# Experimental terminal guards: 2 January 2027

**Research candidate, not a release or recommendation for live play.** Based on release source `efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b` and intended for D70. Three disjoint changes in `src/search.mach` combine a root K+P fallback correction when applicable DTZ is unavailable, a quiescence legal-move witness, and a legal non-excluded-move witness at a reverse-futility cutoff.

Combined source SHA-256 `7dbf85bdca8742b858a70e66cbab8ff0ab2cc094b275fd6cd6a8b747f7db2fb4`; Git blob `0f1e11b185ebf177382fdd3f7cf9636e2b30760d`. A Mac x86-64 build passed 116 Mach tests and 28 independently tablebase-checked K+P/UCI cases. A Pi-native build passed 114 Mach tests and 28 K+P/UCI cases. Test configurations and archival evidence are documented in the research record.

In a legal constructed position the frozen release scored an immediate stalemate +1920 cp and chose it at depth 1; the quiescence-witness component scored the forced move 0 and chose a different legal move unrestricted. Both engines chose the same nonterminal move at depth 2. The witnesses require broader rules, state, TT and multi-thread testing. The reverse-futility guard does not establish correct handling of a synthetic root null-window search with simultaneous root-move restriction and excluded move; that combination has no demonstrated normal call path. Earlier TT exits, other pruning paths and max-ply behavior remain separate.

A selected 12-position ×2 Mac depth-8 screen showed the combined candidate taking 1.119 times baseline wall time with identical reported nodes and best moves in those 24 runs. Mac load varied and this is not a controlled production NPS or Elo estimate. A small guarded Pi clock screen is underway. Do not infer strength from fixed-work timing or these correctness cases.

Keep frozen Riposte and its D70 network as the comparison. Do not deploy this candidate to a bot or call it stronger without independent timed tests at target hardware and clocks. Source and reproducibility context are maintained in the `dev` research files, with private raw evidence retained in the experiment archive.
