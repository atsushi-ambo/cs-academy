# Solutions: HTML and CSS basics

## `render_tag`

Using `html.escape(..., quote=True)` on both attribute values and element text prevents broken markup and HTML injection. Iterating over `attrs.items()` keeps attribute order predictable.

## `css_specificity`

Splitting the selector on whitespace and counting `#id`, `.class`, and element tokens produces the standard `(ids, classes, elements)` tuple, which Python compares lexicographically just like CSS.

## `total_box_width`

Under `border-box`, padding and border are already included in `width`, so only `2 * margin` is added. Under `content-box`, both horizontal padding and horizontal border are added on top of `width` and `2 * margin`.
