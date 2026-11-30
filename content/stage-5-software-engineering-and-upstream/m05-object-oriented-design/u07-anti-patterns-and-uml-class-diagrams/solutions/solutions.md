# Solutions

## Implement the policy in the class box (`LatencyRule`)

The rule has one responsibility. Changing the threshold leaves delivery alone. Each decision takes O(1) time and space.

### Next practice

- Extract a disk usage policy

## Give a group its own probe list (`ProbeGroup`)

The whole creates its parts and holds them in order. With n labels, creation uses O(n) time and space.

### Next practice

- Build a group of independent timers

## Project: build a monitor from its diagram (`Monitor`)

Keep the output stable while changing which object makes each decision.
For h host characters, building the sent message takes O(h) time and space.
The rejected path adds O(1) time and space, excluding the supplied rule's work.

### Next practice

- Refactor a mixed log parser and reporter
