# Abstract

<!-- [P-001] -->
Closed-loop co-design reduces the worst-case tracking error of a 1.2 kg aerial manipulator by 42% under 8 m/s wind in hardware experiments.

# Introduction

<!-- [P-002] -->
Open-loop optimization ignores disturbance during design, so the resulting controllers fail when wind exceeds 6 m/s [@smith2024].

# Method

<!-- [P-003] -->
We optimize the controller and the arm geometry jointly against a wind ensemble, and we evaluate every candidate on the same 50 trajectories.

# Results

<!-- [P-004] -->
The closed-loop design lowers the terminal position error from 1.35 m to 0.87 m on platform A.
