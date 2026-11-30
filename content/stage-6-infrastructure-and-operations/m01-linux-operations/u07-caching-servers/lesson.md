# Caching servers

## Why
Many readers may ask for the same value. A short-lived copy can reduce work for the database.

## Read path

```text
app -> cache -- live value -------> app
          \--- miss -> origin ---> app -> fill cache
```

A live copy returns quickly. A miss makes the app read the origin and fill the cache if it finds a value.

## Example

```python
cache = {"tea": (0, 20)}
now = 20
price, deadline = cache["tea"]
print("hit" if now < deadline else "miss")
```

Expected output:

```text
miss
```

## Common mistakes
A zero price is data. Use the key and deadline to tell whether the entry is usable.
A key can go missing early if the cache server evicts it. The app must handle a miss.
A price can become stale before it expires. Remove its cache entry when you save a change.

## Real-world use
An app can store cached database results in Redis or memcached on a private network.
The original store should remain available to answer misses. Plan for spikes when many copies expire.

## Model explanation
The app saves the new price in the origin and removes the old copy. On the next read, the cache misses. The app loads the new price from the origin and gives its cached copy a new deadline.

## Summary
Read a live copy when possible. Load misses from the origin. Remove old copies after changes.
