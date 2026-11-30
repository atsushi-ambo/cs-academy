# Solutions

## `match_path`

Compare lengths before pairing segments. Save text only for a parameter. For n total path and template
characters, splitting and checking take O(n) time and O(n) extra space.

## `trace_request`

Save the actual response to log its status. Each call adds two trace entries.
This costs amortized O(1) time and O(1) extra space per call, apart from the handler's own work.

## `restart_decision`

Take the lookup as an input. Tests can supply a small function, and the real app can supply a database lookup.
The decision adds O(1) time for these fixed labels and O(1) extra space, apart from lookup costs.

## Next practice

- An access log wrapper
- A room availability service
