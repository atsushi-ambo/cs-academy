# Solutions

## Build a simple factory for alerts (`make_sink`)

The factory keeps the mapping between choices and classes in one place.
With fixed choice names and empty sinks, each construction uses O(1) time and space.

### Next practice

- Build a factory for file and memory stores

## Give a legacy log a modern interface (`LogAdapter`)

The adapter translates one method call without changing either caller or log.
Its own time and space overhead per message is O(1).

### Next practice

- Adapt a dictionary-based log reader

## Project: send alerts through a swappable policy (`deliver`)

The delivery loop keeps order and does not depend on one rule or sink class.
It adds O(n) time and O(1) extra space for n messages, excluding policy and sink costs.

### Next practice

- Send an alert to multiple sinks
