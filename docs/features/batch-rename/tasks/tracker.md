# Tracker — batch-rename

> Status of every task in the epic. `implement` updates `done` as it commits each task.
> States: `todo` · `in_progress` · `blocked` · `review` · `done`.

| # | Task | Layer | Owner | Estimate | Blocked by | Status |
|---|---|---|---|---|---|---|
| T1 | Domain scope matching | domain | TBD lead | S | — | done |
| T2 | Domain rename rules | domain | TBD lead | S | — | done |
| T3 | RenamePlan + collision | domain | TBD lead | M | T1, T2 | done |
| T4 | Batch domain errors | domain | TBD lead | S | — | done |
| T5 | Filesystem adapter | infra | TBD lead | M | T4 | done |
| T6 | Preview snapshot store | infra | TBD lead | S | T4 | done |
| T7 | Preview service | app | TBD lead | M | T3, T5, T6 | done |
| T8 | Apply service | app | TBD lead | M | T3, T5, T6 | done |
| T9 | Reverse service | app | TBD lead | S | T3, T5 | done |
| T10 | CLI commands | ports | TBD lead | M | T7–T9 | done |
| T11 | Wiring + e2e | wiring | TBD lead | S | T10 | done |

**Total:** 11 tasks, ~5 person-days.
