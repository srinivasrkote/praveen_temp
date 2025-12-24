"""
Custom template tags and filters for Notes app.
"""

import markdown
from django import template
from django.utils import timezone
from django.utils.safestring import mark_safe
from datetime import timedelta

register = template.Library()


@register.filter
def days_ago(value):
    """
    Returns a human-readable string describing how many days ago the date was.
    """
    if not value:
        return ''
    
    now = timezone.now()
    diff = now - value
    
    days = diff.days
    hours = diff.seconds // 3600
    minutes = (diff.seconds % 3600) // 60
    
    if days == 0:
        if hours == 0:
            if minutes < 1:
                return 'Just now'
            elif minutes == 1:
                return '1 minute ago'
            else:
                return f'{minutes} minutes ago'
        elif hours == 1:
            return '1 hour ago'
        else:
            return f'{hours} hours ago'
    elif days == 1:
        return 'Yesterday'
    elif days < 7:
        return f'{days} days ago'
    elif days < 14:
        return '1 week ago'
    elif days < 30:
        weeks = days // 7
        return f'{weeks} weeks ago'
    elif days < 60:
        return '1 month ago'
    elif days < 365:
        months = days // 30
        return f'{months} months ago'
    elif days < 730:
        return '1 year ago'
    else:
        years = days // 365
        return f'{years} years ago'


@register.filter
def time_display(value):
    """
    Returns a formatted date/time string.
    """
    if not value:
        return ''
    
    now = timezone.now()
    diff = now - value
    
    if diff.days == 0:
        return value.strftime('%I:%M %p')
    elif diff.days < 7:
        return value.strftime('%A at %I:%M %p')
    elif value.year == now.year:
        return value.strftime('%b %d at %I:%M %p')
    else:
        return value.strftime('%b %d, %Y')


@register.filter
def format_duration(minutes):
    """
    Formats duration in minutes to human-readable string.
    """
    if not minutes:
        return '0m'
    
    hours = minutes // 60
    mins = minutes % 60
    
    if hours > 0 and mins > 0:
        return f'{hours}h {mins}m'
    elif hours > 0:
        return f'{hours}h'
    else:
        return f'{mins}m'


@register.filter
def markdown_to_html(value):
    """
    Converts Markdown text to HTML.
    """
    if not value:
        return ''
    
    md = markdown.Markdown(
        extensions=[
            'markdown.extensions.fenced_code',
            'markdown.extensions.codehilite',
            'markdown.extensions.tables',
            'markdown.extensions.toc',
            'markdown.extensions.nl2br',
            'markdown.extensions.sane_lists',
        ],
        extension_configs={
            'codehilite': {
                'css_class': 'highlight',
                'guess_lang': False,
            }
        }
    )
    
    return mark_safe(md.convert(value))


@register.filter
def truncate_words_html(value, length=30):
    """
    Truncates text to a specified number of words, preserving HTML.
    """
    if not value:
        return ''
    
    words = value.split()
    if len(words) <= length:
        return value
    
    return ' '.join(words[:length]) + '...'


@register.simple_tag
def active_class(request, pattern):
    """
    Returns 'active' if the current path matches the pattern.
    """
    import re
    if re.search(pattern, request.path):
        return 'active'
    return ''


@register.filter
def get_item(dictionary, key):
    """
    Get an item from a dictionary using a key.
    """
    return dictionary.get(key)


@register.inclusion_tag('notes/components/note_card.html')
def note_card(note, show_group=True):
    """
    Renders a note card component.
    """
    return {
        'note': note,
        'show_group': show_group,
    }


@register.inclusion_tag('notes/components/tag_badge.html')
def tag_badge(tag, linked=True):
    """
    Renders a tag badge component.
    """
    return {
        'tag': tag,
        'linked': linked,
    }


@register.inclusion_tag('notes/components/pagination.html', takes_context=True)
def pagination(context, page_obj):
    """
    Renders pagination component.
    """
    request = context['request']
    return {
        'page_obj': page_obj,
        'request': request,
    }
