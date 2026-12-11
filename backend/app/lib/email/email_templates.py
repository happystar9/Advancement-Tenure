"""Turns queued email content into the plain-text and HTML parts of an email, for single
notifications and for the daily summary. Every value is escaped before it goes into HTML."""

from html import escape

NAVY = "#152851"
NAVY_LIGHT = "#c9d5ed"
ORANGE = "#e8772e"
INK = "#131c33"
MUTED = "#5a6479"
LINE = "#d9dfec"
PAGE = "#f4f6fb"
LINK = "#28498f"
FONT = "Arial, Helvetica, sans-serif"
SETTINGS_LABEL = "Change how you get these emails"


def _paragraph_html(text):
    lines = "<br>".join(escape(line) for line in str(text).split("\n"))

    return f'<p style="margin:0 0 16px;">{lines}</p>'


def _button_html(action):
    if not action or not action.get("url"):
        return ""

    return (
        f'<p style="margin:8px 0 0;"><a href="{escape(action["url"])}" '
        f'style="display:inline-block;background:{NAVY};color:#ffffff;text-decoration:none;'
        f'font-weight:600;padding:10px 18px;border-radius:6px;">{escape(action["label"])}</a></p>'
    )


def _layout_html(body_html, settings_link):
    footer = ""

    if settings_link:
        footer = (
            f'<tr><td style="padding:16px 24px;border-top:1px solid {LINE};font:13px/1.5 {FONT};color:{MUTED};">'
            f'<a href="{escape(settings_link)}" style="color:{LINK};">{SETTINGS_LABEL}</a></td></tr>'
        )

    return (
        f'<!doctype html><html><body style="margin:0;padding:0;background:{PAGE};">'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{PAGE};padding:24px 12px;">'
        '<tr><td align="center">'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        f'style="max-width:600px;background:#ffffff;border:1px solid {LINE};border-radius:8px;">'
        f'<tr><td style="background:{NAVY};padding:18px 24px;border-bottom:4px solid {ORANGE};border-radius:8px 8px 0 0;">'
        f'<div style="font:600 12px/1.4 {FONT};letter-spacing:1px;text-transform:uppercase;color:{NAVY_LIGHT};">Snow College</div>'
        f'<div style="font:700 20px/1.3 {FONT};color:#ffffff;">Faculty Reviews</div></td></tr>'
        f'<tr><td style="padding:24px;font:15px/1.6 {FONT};color:{INK};">{body_html}</td></tr>'
        f"{footer}</table></td></tr></table></body></html>"
    )


def _footer_text(settings_link):
    return f"\n\n--\n{SETTINGS_LABEL}: {settings_link}" if settings_link else ""


def render_message(content, settings_link):
    """The text and HTML bodies of one notification."""
    greeting = content.get("greeting") or "Hello,"
    paragraphs = content.get("paragraphs") or []
    action = content.get("action")
    text_parts = [greeting, *paragraphs]

    if action and action.get("url"):
        text_parts.append(f"{action['label']}: {action['url']}")

    text = "\n\n".join(text_parts) + _footer_text(settings_link)
    body_html = _paragraph_html(greeting) + "".join(_paragraph_html(item) for item in paragraphs) + _button_html(action)

    return text, _layout_html(body_html, settings_link)


def _plural(count, word):
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def summary_subject(attention_count, update_count):
    parts = []

    if attention_count:
        parts.append(f"{attention_count} to do")

    if update_count:
        parts.append(_plural(update_count, "update"))

    return "Faculty Reviews: " + ", ".join(parts or ["daily summary"])


def _section_text(title, items):
    if not items:
        return []

    lines = [title]

    for item in items:
        link = f" ({item['url']})" if item.get("url") else ""
        lines.append(f"- {item['line']}{link}")
        lines += [f"  {text}" for paragraph in item.get("detail") or [] for text in str(paragraph).split("\n")]

    return ["\n".join(lines)]


def _section_html(title, items):
    if not items:
        return ""

    rows = []

    for item in items:
        link = ""

        if item.get("url"):
            link = f' <a href="{escape(item["url"])}" style="color:{LINK};">Open</a>'

        detail = "".join(
            f'<div style="margin:4px 0 0;font-size:14px;color:{MUTED};">'
            + "<br>".join(escape(text) for text in str(paragraph).split("\n")) + "</div>"
            for paragraph in item.get("detail") or []
        )
        rows.append(f'<li style="margin:0 0 12px;"><strong>{escape(item["line"])}</strong>{link}{detail}</li>')

    return (
        f'<p style="margin:0 0 8px;font:700 12px/1.4 {FONT};letter-spacing:1px;color:{MUTED};">{escape(title)}</p>'
        f'<ul style="margin:0 0 20px;padding-left:20px;">{"".join(rows)}</ul>'
    )


def render_summary(first_name, attention, updates, app_link, settings_link):
    """Subject, text and HTML for one person's daily summary. `attention` and `updates`
    are lists of {line, url}."""
    greeting = f"Good morning, {first_name}." if first_name else "Good morning."
    subject = summary_subject(len(attention), len(updates))
    text_parts = [greeting, *_section_text("NEEDS ATTENTION", attention), *_section_text("UPDATES", updates)]

    if app_link:
        text_parts.append(f"Open Faculty Reviews: {app_link}")

    text = "\n\n".join(text_parts) + _footer_text(settings_link)
    body_html = (
        _paragraph_html(greeting)
        + _section_html("NEEDS ATTENTION", attention)
        + _section_html("UPDATES", updates)
        + _button_html({"label": "Open Faculty Reviews", "url": app_link} if app_link else None)
    )

    return subject, text, _layout_html(body_html, settings_link)
