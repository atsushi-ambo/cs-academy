# Solutions

## `lookup_record`

The outer lookup models the existence of the name. The inner lookup models the query type. Real NODATA uses NOERROR and has no requested answer.

Expected O(1) time and O(1) extra space for bounded key lengths.

## `cache_answer`

The type belongs in the key because one name can serve more than one type of record.

Expected O(1) time and O(1) extra space for bounded key lengths.

## `resolve_alias`

The final allowed jump still leaves a name to check. A bounded loop returns even when aliases repeat.

Expected O(j + 1) time for j allowed jumps, using bounded keys, and O(1) extra space.

## Next practice

- Alias Chain with a Missing Target
- Two Record Types with Different Expiry Times
