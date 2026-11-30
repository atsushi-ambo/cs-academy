# Compare Redis and memcached replies

This optional lab is ungraded. Use fresh, disposable instances of both servers on loopback only.
Use unused ports 16379 and 11212. Start each server in a separate terminal on your own machine.

```sh
redis_lab=$(mktemp -d) &&
    redis-server --bind 127.0.0.1 --port 16379 --dir "$redis_lab" --save '' --appendonly no
```

```sh
memcached -l 127.0.0.1 -p 11212 -U 0
```

The fresh directory keeps Redis from loading a snapshot left by another instance.
Wait for your Redis terminal to show that it is ready to accept connections.
Keep the memcached process running in its own terminal. It can start without printing a message.
If either process exits or reports a startup error, stop before using its client.
For a busy port, choose an unused one and use it in the start and client commands.

## Check Redis TTL

With your private Redis instance running, try:

```sh
redis-cli -h 127.0.0.1 -p 16379 --raw SET lesson:tea 4
redis-cli -h 127.0.0.1 -p 16379 --raw GET lesson:tea
redis-cli -h 127.0.0.1 -p 16379 --raw TTL lesson:tea
redis-cli -h 127.0.0.1 -p 16379 --raw TTL lesson:absent
```

Expect `OK`, `4`, `-1` and `-2` in order.
Run `redis-cli -h 127.0.0.1 -p 16379 --raw EXPIRE lesson:tea 60` to give the key 60 seconds.
Check TTL again promptly. It should now report seconds remaining.
Delete that sample key with `redis-cli -h 127.0.0.1 -p 16379 --raw DEL lesson:tea`. TTL should then return -2.

## Read memcached replies

With your private memcached instance running, send it a few lines over TCP using nc.
`set lesson:tea 0 60 1` specifies a key, flags, expiry in seconds, and the byte count.
The value `4` is one byte. The line endings for this text protocol are CR followed by LF.

```sh
printf 'set lesson:tea 0 60 1\r\n4\r\nget lesson:tea\r\nget lesson:absent\r\nquit\r\n' | nc 127.0.0.1 11212
```

Expect `STORED`, a `VALUE lesson:tea 0 1` line, the value `4`, then `END` twice.
The first END closes the hit reply. The second END is the entire reply for a miss.

## Check your notes
- Explain the difference between Redis TTL replies -1 and -2.
- Point to the part of the memcached output that shows the hit.
- Stop both practice instances when you finish.
