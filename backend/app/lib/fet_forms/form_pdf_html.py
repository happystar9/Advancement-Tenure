import hashlib
from html import escape

from app.lib.fet_forms.form_pdf_content import FORM_C_CONTENT, FORM_D_CONTENT

FORM_D_TITLE = "Comprehensive Review (Form D)"
DISSENT_TITLE = "Dissenting Comprehensive Review (Form D)"
SYNOPSIS_TITLE = "A&T Interview Synopsis"

# SharePoint converts this HTML the way Word would, so keep the styling to basic CSS.
_STYLE = """
body { font-family: Calibri, Arial, sans-serif; font-size: 11pt; color: #111111; }
h1 { font-size: 16pt; text-align: center; margin: 0 0 2pt 0; }
h2 { font-size: 13pt; margin: 14pt 0 4pt 0; border-bottom: 1px solid #555555; }
h3 { font-size: 11pt; margin: 10pt 0 2pt 0; }
p { margin: 2pt 0 6pt 0; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 8pt 0; }
th, td { border: 1px solid #888888; padding: 4pt; text-align: left; vertical-align: top; }
th { background: #eeeeee; }
th.field { width: 32%; }
.subtitle { text-align: center; color: #555555; margin-bottom: 10pt; }
.muted { color: #555555; }
"""
_ACK_LABELS = {"agreed": "Agreed", "disagreed": "Disagreed", "pending": "Not yet decided"}


def html_digest(html):
    return hashlib.sha256(html.encode("utf-8")).hexdigest()


def form_c_html(payload, context=None):
    context = context or {}
    content = FORM_C_CONTENT.get(payload.get("formType")) or FORM_C_CONTENT["c1"]
    header = [
        ("Faculty Name", payload.get("facultyName")),
        ("Reviewer Name", context.get("reviewerName")),
        ("Course Observed", payload.get("courseObserved")),
        ("Date", payload.get("date")),
    ]

    if content["isClass"]:
        header.append(("Number of Students", payload.get("numberOfStudents")))
        header.append(("Time / Room", payload.get("dayTimeRoom")))

    criteria = payload.get("criteria") or []
    evidence = context.get("evidence") or []
    parts = [_field_table(header)]

    for index, (number, title) in enumerate(content["criteria"]):
        item = criteria[index] if index < len(criteria) else {}
        names = [entry.get("name") for entry in evidence if entry.get("criterionIndex") == index]
        fields = [
            ("Rating", item.get("rating")),
            (content["evidenceLabel"], item.get("moments")),
            ("Comments", item.get("comments")),
        ]

        if names:
            fields.append(("Attached evidence", "\n".join(str(name or "") for name in names)))

        parts.append(f"<h3>{escape(f'{number}. {title}')}</h3>{_field_table(fields)}")

    for key, title in content["prompts"]:
        parts.append(f"<h3>{escape(title)}</h3><p>{_answer(payload.get(key))}</p>")

    return html_page(content["title"], f"Form {content['label']}", "".join(parts))


def form_d_html(payload, context=None):
    context = context or {}
    header = payload.get("header") or {}
    parts = [
        _field_table([
            ("Faculty Member Being Reviewed", header.get("facultyName")),
            ("Review Type", header.get("undergoing")),
            ("Reviewer Name", header.get("reviewerName")),
            ("Date", header.get("date")),
        ]),
    ]
    criteria = payload.get("criteria") or {}

    for section in FORM_D_CONTENT:
        parts.append(f"<h2>{escape(section['title'])}</h2>")
        items = criteria.get(section["id"]) or []

        for index, title in enumerate(section["items"]):
            item = items[index] if index < len(items) else {}
            fields = [
                ("Rating", item.get("impression")),
                ("Evidence", item.get("evidence")),
                ("Comments", item.get("comments")),
            ]
            parts.append(f"<h3>{escape(f'{index + 1}. {title}')}</h3>{_field_table(fields)}")

    if str(payload.get("actionPlan") or "").strip():
        parts.append(f"<h2>Action Plan</h2><p>{_text(payload.get('actionPlan'))}</p>")

    if context.get("acknowledgments"):
        parts.append(_acknowledgments_table(context["acknowledgments"]))

    title = context.get("title") or FORM_D_TITLE

    return html_page(title, context.get("subtitle") or "", "".join(parts))


def synopsis_html(text, context=None):
    context = context or {}
    fields = _field_table([
        ("Faculty Member", context.get("candidateName")),
        ("Review", context.get("reviewLabel")),
    ])

    return html_page(SYNOPSIS_TITLE, "", f"{fields}<h2>Notes</h2><p>{_answer(text)}</p>")


def html_page(title, subtitle, body):
    subtitle_html = f'<p class="subtitle">{escape(subtitle)}</p>' if subtitle else ""

    return (
        '<!DOCTYPE html><html><head><meta charset="utf-8">'
        f"<title>{escape(title)}</title><style>{_STYLE}</style></head>"
        f"<body><h1>{escape(title)}</h1>{subtitle_html}{body}</body></html>"
    )


def _acknowledgments_table(acknowledgments):
    rows = "".join(
        "<tr>"
        f"<td>{_text(row.get('name'))}</td>"
        f"<td>{_text(row.get('role'))}</td>"
        f"<td>{escape(_ACK_LABELS.get(row.get('status'), 'Not yet decided'))}</td>"
        f"<td>{escape(str(row.get('decidedAt') or '')[:10])}</td>"
        "</tr>"
        for row in acknowledgments
    )

    return (
        "<h2>FET Member Agreement</h2><table>"
        "<tr><th>Name</th><th>Role</th><th>Decision</th><th>Date</th></tr>"
        f"{rows}</table>"
    )


def _field_table(fields):
    rows = "".join(
        f'<tr><th class="field">{escape(label)}</th><td>{_answer(value)}</td></tr>'
        for label, value in fields
    )

    return f"<table>{rows}</table>"


def _answer(value):
    text = str(value or "").strip()

    return _text(text) if text else '<span class="muted">None given</span>'


def _text(value):
    return escape(str(value or "")).replace("\n", "<br>")
