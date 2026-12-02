import markdown
import bleach
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

ALLOWED_TAGS = [
    "p",
    "strong",
    "em",
    "ul",
    "ol",
    "li",
    "h1",
    "h2",
    "h3",
    "h4",
    "blockquote",
    "code",
    "pre",
    "hr",
    "br",
]


@register.filter
def markdown_format(value):
    html = markdown.markdown(value, extensions=["extra", "nl2br", "sane_lists"])

    clean_html = bleach.clean(html, tags=ALLOWED_TAGS, strip=True)

    return mark_safe(clean_html)
