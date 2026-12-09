# Hands-on · merge sorted timelines with heapq.merge

This is optional. Run Python 3 in your terminal to merge pre-sorted timelines lazily with `heapq.merge` and `itertools.islice`.

```sh
python3 -c '
import heapq, itertools
t1 = [(109, "p9"), (104, "p4"), (101, "p1")]
t2 = [(108, "p8"), (105, "p5"), (102, "p2")]
t3 = [(107, "p7"), (103, "p3")]
top3 = list(itertools.islice(heapq.merge(t1, t2, t3, reverse=True), 3))
print(top3)
'
```

Expect:

```text
[(109, 'p9'), (108, 'p8'), (107, 'p7')]
```

Because `heapq.merge` is lazy, it only pulls enough items from each timeline to produce the requested page size (`3`) rather than sorting every historical post.

- [ ] Run the one-liner and confirm the top 3 items are printed in descending timestamp order.
- [ ] Change `3` to `5` and verify the next two posts appear in order.
