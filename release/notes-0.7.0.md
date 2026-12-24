# Machete 0.7.0 · Titan

Download your platform archive **and machete.nnue**. Extract both into one directory. Verify them with SHA256SUMS. In a UCI session, `position startpos` followed by `directeval` should report phase 0 and 30 cp.

Titan ships a 2,048-wide SCReLU evaluator with 128 phase and king-position banks. The optimized engine updates cached accumulators from piece bitboard differences. It uses the full checkpoint 36 network.

The main opportunity for contributors is search speed. On 256 paired starts TitanFast scored 63.77% against P14 at equal nodes and 51.17% at equal time. The timed result was inconclusive. Please test both budgets.

- [Source and build instructions](https://github.com/NickDrohan/machete/tree/v0.7.0)
- [Speed and integer parity harness](https://github.com/NickDrohan/machete/tree/v0.7.0/harness/titan)
- [Network layout, training provenance and match PGNs](https://github.com/NickDrohan/machete/tree/v0.7.0/release/titan-070)

Built with Mach 8.24.3. The tagged source passed debug and release tests on Intel macOS. Native Linux x86-64 and Intel macOS passed integer parity checks. Windows x86-64 and both ARM64 targets are cross-builds, without native validation of these exact binaries.
