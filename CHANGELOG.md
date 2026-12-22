# Changelog

## 0.3.0 – Core reliability maintenance (in progress)

### Fixed
- Apply the numeric result-range guard to numeric literals and unary operations in the safe evaluator. This closes a validation gap where an oversized integer literal could bypass the result-range check.
- Add regression tests for oversized integer literals, unary results, and absolute-value results.

### Validation
- Android build and full regression validation are pending for this maintenance branch.
