"""Template filter: 125000 -> '125,000 ₫' (prices are integer VND, A-12)."""

from django import template

register = template.Library()


@register.filter
def vnd(value):
    try:
        return f"{int(value):,} ₫"
    except (TypeError, ValueError):
        return value
