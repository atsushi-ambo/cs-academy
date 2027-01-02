# Solutions for Computational Thinking and Algorithms

## `halving_steps`

Start `steps` at `0`. While `pages > 1`, divide `pages` by `2` using floor division (`pages //= 2`) and add `1` to `steps`. When `pages` starts at `1`, `0`, or a negative number, the loop body does not run and the function immediately returns `0`.

## `ticket_price`

Check the narrowest lower bound first (`age < 6` before `age < 18`) so young children do not match the youth bracket by mistake. Then check `age >= 65` for seniors, and fall back to `1500` for adults ages 18 through 64.

## `count_countdown`

Create an empty list `result` and step a counter `current` down by `1` while `current > 0`. Appending before decrementing ensures the list begins at `start` and ends at `1`. If `start <= 0`, the loop never executes and `[]` is returned.
