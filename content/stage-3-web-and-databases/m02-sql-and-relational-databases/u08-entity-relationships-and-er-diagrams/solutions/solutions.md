# Solutions: Entity relationships: one-to-one, one-to-many, many-to-many (ER diagrams)

## `valid_cards`

The known set models a foreign key. The seen set models uniqueness. For s servers and c cards the check takes average O(s + c) time and O(s + c) space.

Next practice: Validate a One-to-One Device Alias.

## `servers_by_site`

Each site owns a list of its children. Two passes take average O(s + r) time and O(s + r) space for s sites and r rows.

Next practice: Group Alerts by Service.

## `add_link`

Both references must exist and the pair must be new. For fixed-size ids, the set operations take average O(1) time and O(1) extra space per link.

Next practice: List Both Sides of a Role Assignment.
