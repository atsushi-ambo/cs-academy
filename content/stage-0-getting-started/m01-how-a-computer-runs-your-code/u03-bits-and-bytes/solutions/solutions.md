# Practice solutions

## `to_binary`

Each pass of the loop takes the last binary digit with `n % 2` and drops it with `n // 2`.
New digits go on the left, because the first remainder is the right-most digit. Zero needs its own case:
the loop would run zero times and return an empty text.
For k output digits, there are k passes. Adding a digit on the left copies the text built so far, so the solution takes Θ(k²) character work and O(k) space.

## `from_binary`

Doubling the total moves every earlier digit one place up. Adding the new digit fills the last place.
Time is O(k) for k characters and extra space is O(1) (the total).

## `bits_needed`

Start at one digit and add one each time n can still be halved. A number below 2 is one digit.
Time is O(log n) and extra space is O(1).

## Next practice

LeetCode Explore: Introduction to Bit Manipulation (Number of 1 Bits, Binary Number with Alternating Bits).
Problem names: Add Binary, Convert a Number to Hexadecimal.
