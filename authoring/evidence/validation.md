# Validation status

Verified in the authoring environment:

- `task.toml` parses as schema 1.4.
- The independent oracle generated all five sealed objective files without importing the reference solution.
- The reference solved all five sealed markets.
- Every reference output passed the runtime verifier's equilibrium-witness checks against the independent optima.
- The public reference output was generated from `environment/app/data/example.json`.
- Python sources compile and shell scripts pass syntax checks.

The reference hidden-case runtimes observed during authoring were about 22 to 27 seconds when the five cases were run concurrently on the authoring host. The replay contract allows 90 seconds per case. Runtime is stated to the agent and is not an undisclosed grading condition.
