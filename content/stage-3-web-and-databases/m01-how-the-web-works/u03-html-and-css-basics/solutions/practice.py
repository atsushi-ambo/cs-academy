def render_tag(tag, text, attrs=None):
    import html

    attr_str = ""
    if attrs:
        parts = [f'{k}="{html.escape(str(v), quote=True)}"' for k, v in attrs.items()]
        attr_str = " " + " ".join(parts)
    safe_text = html.escape(str(text), quote=True)
    return f"<{tag}{attr_str}>{safe_text}</{tag}>"


def css_specificity(selector):
    ids = 0
    classes = 0
    elements = 0
    for token in selector.split():
        if token.startswith("#"):
            ids += 1
        elif token.startswith("."):
            classes += 1
        else:
            elements += 1
    return (ids, classes, elements)


def total_box_width(width, padding=0, border=0, margin=0, border_box=False):
    if border_box:
        return width + 2 * margin
    return width + 2 * padding + 2 * border + 2 * margin
