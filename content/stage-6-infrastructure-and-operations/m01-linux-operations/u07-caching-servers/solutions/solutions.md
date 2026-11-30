# Solutions

## `cache_ttl`

A missing or expired entry has no usable value. A stored None deadline has a separate result. One dictionary lookup and fixed-size checks take O(1) average time and O(1) extra space.

## `fetch_price`

A hit returns before checking the origin. A miss with a price fills one cache entry. The dictionary operations take O(1) average time and O(1) extra space for fixed-size keys.

## `change_price`

The next cache miss can load the updated value. Removing the key with a default also handles a retry. Time is O(1) on average and extra space is O(1) for fixed-size keys.

## Next practice

- Price Cache Trace
- Cache Miss After a Catalog Update
