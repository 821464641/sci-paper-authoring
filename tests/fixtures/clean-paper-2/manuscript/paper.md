# Abstract

<!-- [P-001] -->
Closed-loop co-design reduces the worst-case tracking error of a 1.2 kg aerial manipulator by 42% under 8 m/s wind.

# Introduction

<!-- [P-002] -->
Open-loop optimization ignores disturbance during design, so controllers fail when wind exceeds 6 m/s [@smith2024].

Our contributions are:

- A controller that rejects wind disturbance.
- An arm geometry optimized jointly with the controller.
- A hardware validation on two platforms.
- An ablation that isolates the disturbance observer.

# Method

<!-- [P-003] -->
We adopt robust controller synthesis and evaluate every candidate on the same 50 trajectories.

# Results

<!-- [P-004] -->
The closed-loop design lowers the terminal position error from 1.35 m to 0.87 m on platform A, with a 95% CI of [0.81, 0.93].
