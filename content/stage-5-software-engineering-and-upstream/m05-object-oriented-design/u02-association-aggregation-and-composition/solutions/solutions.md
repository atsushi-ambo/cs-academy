# Practice solutions

## `DeployJob`

This is association. The notifier arrives as an argument, is used, and is forgotten when the call ends, so one job can talk to any notifier. The job copies its step list so later edits by the caller cannot change it. A run visits each step once: O(n) time for n steps and O(1) extra space.

## `Team`

This is aggregation. The team stores references to servers it did not create and never copies them, so two teams can share one server and removing a server from a team does not end the server. Membership uses `is`, because two different servers can compare equal. Add, remove, and find scan the list: O(n) time and O(1) extra space. `servers()` copies the list in O(n) time and O(n) space, so callers cannot edit the private list.

## `Service`

The service holds its parts and delegates to them. It calls only `run()` and `send()`, so any object with those methods works, including a test double. The failure count and the open-alert flag belong to the service and are changed only by `poll()`. Each poll takes O(1) time and O(1) space.

## Next practice

Draw the has-a links of a program you use at work and mark each as aggregation or composition. Then try LeetCode Explore "Design" style problems: Design Parking System, Design Underground System. Notice which objects are shared and which are owned.
