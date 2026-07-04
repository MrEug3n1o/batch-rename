# Epic — batch-rename

> **Spec:** [spec.md](../spec.md) · **Design:** [sad.md](../sad.md) · **CLI contract:** [cli.md](../contracts/cli.md) · **ADRs:** [adr/](../adr/)

## Goal

Ship safe batch file renaming in the renamer CLI: preview before apply, collision abort, manifest-based undo, and plain-language errors — satisfying spec §2 goals for Developer confidence, preview-first workflow, and recovery.

## Scope

- **In:** `domain/`, `infra/`, `app/`, `cli/commands/` for preview, apply, undo; JSON snapshot and manifest persistence.
- **Out:** GUI, file content mutation, cloud-sync reconciliation (spec §3 non-goals).

## Task map

```mermaid
flowchart LR
    T1[T1 scope] --> T3
    T2[T2 rules] --> T3[T3 plan]
    T4[T4 errors] --> T5
    T4 --> T6
    T3 --> T7
    T3 --> T8
    T3 --> T9
    T5[T5 filesystem] --> T7
    T5 --> T8
    T5 --> T9
    T6[T6 preview store] --> T7
    T6 --> T8
    T7 --> T10
    T8 --> T10
    T9 --> T10
    T10[T10 CLI] --> T11[T11 wiring e2e]
```

## Tasks

See [tracker.md](./tracker.md) for status. Machine contract: [tasks.json](../tasks.json).

| # | Task | Layer | Blocked by | DoD (short) |
|---|---|---|---|---|
| T1 | Domain scope matching | domain | — | recursive/flat/hidden tests green |
| T2 | Domain rename rules | domain | — | literal/numbering/regex tests green |
| T3 | RenamePlan + collision | domain | T1, T2 | collision abort tests green |
| T4 | Batch domain errors | domain | — | error code mapping tests green |
| T5 | Filesystem adapter | infra | T4 | two-phase rename tests green |
| T6 | Preview snapshot store | infra | T4 | snapshot round-trip tests green |
| T7 | Preview service | app | T3, T5, T6 | preview leaves disk unchanged |
| T8 | Apply service | app | T3, T5, T6 | apply + manifest + summary |
| T9 | Reverse service | app | T3, T5 | undo restores names |
| T10 | CLI commands | ports | T7–T9 | matches cli.md contract |
| T11 | Wiring + e2e | wiring | T10 | subprocess e2e tests green |

## Risks / Hard rules

- Preview/apply parity (ADR-0001): T3 plan is single source of truth.
- Collision abort entire batch (spec): T3 blocks before any rename.
- Permission skip ≠ collision abort (sad §4): T8 handles separately.
- No path escape outside declared folder (spec §6.1).
