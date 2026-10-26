# Baseline matrix

The shipped starter preserves the CLI and output shape but does not solve the equilibrium problem. It fails the scientific verifier on every sealed case.

The reference solution was evaluated on all five deterministic sealed cases. Each reference witness passed the verifier's independent equilibrium checks and every recomputed weighted objective agreed with the independently generated sealed optimum.

The largest observed difference between a reference objective and the independently generated scalar optimum was approximately `1.8e-5`. The published optimal-objective tolerance is `1e-4`.

The hidden case dimensions are identical to those stated in the agent-visible contract: 4 buyers, 10 goods, 3 budget scenarios, and 6 objective weights.
