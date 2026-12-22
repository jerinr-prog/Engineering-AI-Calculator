# Changelog

## 0.3.0 – Core reliability maintenance (in progress)

### Added
- Persistent on-device calculation history, limited to the latest 50 successful calculations.
- A history viewer and confirmation-protected clear-history action.
- Atomic history-file updates and recovery from missing, malformed, or unexpected history data.

### Fixed
- Apply the numeric result-range guard to numeric literals and unary operations in the safe evaluator. This closes a validation gap where an oversized integer literal could bypass the result-range check.
- Add regression tests for oversized integer literals, unary results, and absolute-value results.
- Clarify equation-solver output for identities (all real values) and constant contradictions (no solution), with regression tests.
- Reject extra electrical inputs that would otherwise be silently ignored, and guard derived DC results against numeric overflow.
- Reject invalid square-root inputs, division by zero, and factorial values above the supported limit.

### Validation
- 32 regression tests passed and the ARM64 Android debug APK build completed successfully on 2026-12-22. Physical-device installation and runtime checks remain pending.
