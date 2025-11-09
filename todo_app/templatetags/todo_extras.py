from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter
def priority_badge(priority):
    colors = {
        'low': 'bg-info',
        'medium': 'bg-warning',
        'high': 'bg-danger'
    }
    
    return mark_safe(f'<span class="badge {colors.get(priority, "bg-secondary")}">{priority.capitalize()}</span>')

@register.simple_tag
def get_due_date_class(todo):
    if todo.completed:
        return "text-muted"
    elif todo.is_overdue():
        return "text-danger"
    elif todo.due_date:
        return "text-success"
    return ""
