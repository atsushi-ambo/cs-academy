# HTML and CSS basics

## Why

HTML describes the structure and meaning of a web page, while CSS controls how elements look and fit together. Even when you build backend APIs, understanding HTML escaping, CSS selectors, and the box model helps you render safe pages and debug UI issues quickly.

## HTML elements and escaping

An HTML element has an opening tag, optional attributes, content, and a closing tag:

```html
<a href="/notes/1" class="note-link">Read note</a>
```

Always escape untrusted text before inserting it into HTML (`<` -> `&lt;`, `>` -> `&gt;`, `&` -> `&amp;`, `"` -> `&quot;`). Python's `html.escape(text, quote=True)` handles all of these.

## CSS selectors and specificity

When multiple rules match the same element, the browser compares **specificity** as a tuple `(id_count, class_count, element_count)`:

- `#header` -> `(1, 0, 0)`
- `.card .title` -> `(0, 2, 0)`
- `nav ul li a` -> `(0, 0, 4)`

Higher tuples win left to right, so a single ID `(1, 0, 0)` beats any number of classes `(0, 5, 0)`. If two rules tie, the later one in the stylesheet wins.

## The CSS box model

Every box has four layers from inside out: **content**, **padding**, **border**, and **margin**.

- With `box-sizing: content-box` (default): `outer width = width + 2*padding + 2*border + 2*margin`.
- With `box-sizing: border-box`: `width` already includes padding and border, so `outer width = width + 2*margin`.

## Common mistakes

- Interpolating user strings directly into HTML without escaping.
- Using `<div>` for everything instead of semantic tags like `<nav>`, `<main>`, `<ul>`, `<button>`.
- Forgetting `box-sizing: border-box` and wondering why a `100%`-wide box with padding overflows.
