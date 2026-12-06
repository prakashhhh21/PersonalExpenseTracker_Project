# Project memory

## Product intent & audience

- Python CLI "Personal Expense Tracker with CSV" (`expense_tracker.py`) storing data in `expenses.csv`.
- Audience: a beginner Python learner who wants readable, maintainable code for study and reuse.
- Considered complete: add, view, filter, summary, edit, delete all implemented and verified.

## Brand personality & voice

- Not applicable (developer tool, no brand surface).

## Visual design & UX direction

- Menu-driven CLI (numbered options 1–6) with formatted, adaptive-width table output for expense lists.
- Friendly, non-crashing error messages; prompts re-ask on invalid input rather than exiting.
- Date input accepts Enter as shorthand for today; edit flow uses Enter to keep a field unchanged.
- Destructive actions (delete) show the record and require y/n confirmation; invalid selection or Enter cancels safely.
- Empty-file states handled gracefully ("nothing to edit/delete yet") instead of errors.

## Decisions, constraints & rationale

- Standard library only (`csv`, `os`, `datetime`) — per explicit requirement; no external deps or database.
- CSV schema: Date (YYYY-MM-DD), Category, Amount, Description/Note.
- Modular functions with single responsibilities plus docstrings and inline comments for beginner readability.
- File auto-created with headers if missing; empty/blank rows skipped; `DictReader`/`DictWriter` used; save-all helper used by edit/delete (full rewrite).
- Amount must be a positive number; description optional; date validated as real YYYY-MM-DD.
- Summary shows per-category totals with percentage share, sorted largest-first, plus grand total.
- Filtering supported by category, exact date, and amount range.
- Edit re-validates dates and amounts before writing to prevent file corruption.

## Open questions & assumptions

- Assumed single-user, local-file usage; no concurrent access or CSV locking.
- Currency is unspecified — amounts are plain numbers with no symbol formatting.
- No further feature requests pending; future ideas (e.g. persistence formats, reports) not discussed.