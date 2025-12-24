"""
Context processors for Notes app.
"""

from .models import Group, Tag
from django.db.models import Count, Q


def sidebar_context(request):
    """Add sidebar data to all templates."""
    if not request.user.is_authenticated:
        return {}
    
    groups = Group.objects.annotate(
        note_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('order', 'name')
    
    popular_tags = Tag.objects.annotate(
        note_count=Count('notes', filter=Q(notes__is_archived=False))
    ).filter(note_count__gt=0).order_by('-note_count')[:15]
    
    # Get user preferences for dark mode
    dark_mode = False
    if hasattr(request.user, 'preferences'):
        dark_mode = request.user.preferences.dark_mode
    
    return {
        'sidebar_groups': groups,
        'sidebar_tags': popular_tags,
        'dark_mode': dark_mode,
    }
