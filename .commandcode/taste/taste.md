# Taste

- On Windows PowerShell 5.1, never runs inline `python -c` with nested quotes; prefers writing a helper script file (e.g. `.tmp/_task_helper.py`) and executing that instead. Confidence: 0.65
- When changing a KiCad schematic, prefers non-destructive edits: keep existing electrical parts in place and mark them as excluded (`in_bom no`, `on_board no`, `dnp yes`) rather than deleting them. Confidence: 0.7
