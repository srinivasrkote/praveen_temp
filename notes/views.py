"""
Views for Personal Notes application.
"""

import json
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q, Count, Sum, Avg
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.views.decorators.http import require_POST, require_GET
from datetime import timedelta

from .models import Note, Tag, Group, TimeEntry, UserPreferences, NoteVersion, QuickNote, FileAttachment
from .forms import (
    CustomLoginForm, NoteForm, TagForm, GroupForm,
    TimeEntryForm, SearchForm, FilterForm, UserPreferencesForm, QuickNoteForm,
    FileAttachmentForm
)


# Authentication Views
class CustomLoginView(LoginView):
    """Custom login view with styled form."""
    form_class = CustomLoginForm
    template_name = 'registration/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    """Custom logout view."""
    next_page = 'login'


# Dual Password Authentication Views (using hardcoded passwords from .env)

def dual_login_step1(request):
    """First step of dual password login - first password only."""
    from django.contrib.auth import login
    
    # Get the first password from environment
    env_password1 = os.environ.get('DUAL_PASSWORD_1', '')
    
    if not env_password1:
        messages.error(request, 'Dual password authentication is not configured.')
        return redirect('login')
    
    # Clear any existing step1 data on GET
    if request.method == 'GET':
        request.session.pop('dual_step1_passed', None)
    
    if request.method == 'POST':
        password1 = request.POST.get('password1', '')
        
        if password1 == env_password1:
            # Mark step 1 as passed
            request.session['dual_step1_passed'] = True
            return redirect('dual_login_step2')
        else:
            messages.error(request, 'Invalid password.')
    
    return render(request, 'registration/dual_login_step1.html')


def dual_login_step2(request):
    """Second step of dual password login - second password."""
    from django.contrib.auth import login
    from django.contrib.auth.models import User
    
    # Check if step 1 was completed
    if not request.session.get('dual_step1_passed'):
        messages.error(request, 'Please complete step 1 first.')
        return redirect('dual_login_step1')
    
    # Get the second password from environment
    env_password2 = os.environ.get('DUAL_PASSWORD_2', '')
    
    if not env_password2:
        messages.error(request, 'Dual password authentication is not configured.')
        return redirect('login')
    
    if request.method == 'POST':
        password2 = request.POST.get('password2', '')
        
        if password2 == env_password2:
            # Clear session data
            request.session.pop('dual_step1_passed', None)
            
            # Get or create a Django User for session management
            user, created = User.objects.get_or_create(
                username='dual_auth_user',
                defaults={
                    'is_staff': False,
                    'is_superuser': False,
                }
            )
            
            # Log in the user
            login(request, user)
            messages.success(request, 'Welcome! Login successful.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid second password.')
    
    return render(request, 'registration/dual_login_step2.html')


# Helper Functions
def get_user_preferences(user):
    """Get or create user preferences."""
    prefs, created = UserPreferences.objects.get_or_create(user=user)
    return prefs


def apply_filters(queryset, request):
    """Apply filters from request to note queryset."""
    # Search query
    q = request.GET.get('q', '').strip()
    if q:
        queryset = queryset.filter(
            Q(title__icontains=q) |
            Q(content__icontains=q) |
            Q(tags__name__icontains=q)
        ).distinct()
    
    # Group filter
    group_id = request.GET.get('group')
    if group_id:
        queryset = queryset.filter(group_id=group_id)
    
    # Tag filter
    tag_ids = request.GET.getlist('tags')
    if tag_ids:
        queryset = queryset.filter(tags__id__in=tag_ids).distinct()
    
    # Date range filter
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    if date_from:
        queryset = queryset.filter(created_at__date__gte=date_from)
    if date_to:
        queryset = queryset.filter(created_at__date__lte=date_to)
    
    # Archived filter
    show_archived = request.GET.get('show_archived')
    if not show_archived:
        queryset = queryset.filter(is_archived=False)
    
    # Sorting
    sort = request.GET.get('sort', '-updated_at')
    valid_sorts = ['-updated_at', '-created_at', 'created_at', 'title', '-title']
    if sort in valid_sorts:
        queryset = queryset.order_by('-is_pinned', sort)
    else:
        queryset = queryset.order_by('-is_pinned', '-updated_at')
    
    return queryset


# Dashboard View
@login_required
def dashboard(request):
    """Main dashboard view."""
    prefs = get_user_preferences(request.user)
    
    # Recent notes
    recent_notes = Note.objects.filter(is_archived=False).order_by('-updated_at')[:10]
    
    # Pinned notes
    pinned_notes = Note.objects.filter(is_pinned=True, is_archived=False)[:5]
    
    # Favorite notes
    favorite_notes = Note.objects.filter(is_favorite=True, is_archived=False)[:5]
    
    # Stats
    total_notes = Note.objects.filter(is_archived=False).count()
    total_tags = Tag.objects.count()
    total_groups = Group.objects.count()
    
    # Notes created this week
    week_ago = timezone.now() - timedelta(days=7)
    notes_this_week = Note.objects.filter(created_at__gte=week_ago, is_archived=False).count()
    
    # Most used tags
    popular_tags = Tag.objects.annotate(
        usage_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('-usage_count')[:10]
    
    # Quick notes
    quick_notes = QuickNote.objects.filter(is_converted=False)[:5]
    
    context = {
        'recent_notes': recent_notes,
        'pinned_notes': pinned_notes,
        'favorite_notes': favorite_notes,
        'total_notes': total_notes,
        'total_tags': total_tags,
        'total_groups': total_groups,
        'notes_this_week': notes_this_week,
        'popular_tags': popular_tags,
        'quick_notes': quick_notes,
        'quick_note_form': QuickNoteForm(),
        'search_form': SearchForm(),
    }
    return render(request, 'notes/dashboard.html', context)


# Note Views
@login_required
def note_list(request):
    """List all notes with filtering and pagination."""
    prefs = get_user_preferences(request.user)
    
    queryset = Note.objects.all()
    queryset = apply_filters(queryset, request)
    
    # Pagination
    per_page = prefs.notes_per_page
    paginator = Paginator(queryset, per_page)
    page = request.GET.get('page', 1)
    notes = paginator.get_page(page)
    
    context = {
        'notes': notes,
        'search_form': SearchForm(initial={'q': request.GET.get('q', '')}),
        'filter_form': FilterForm(initial={
            'group': request.GET.get('group'),
            'sort': request.GET.get('sort', '-updated_at'),
            'show_archived': request.GET.get('show_archived'),
        }),
        'current_filters': {
            'q': request.GET.get('q', ''),
            'group': request.GET.get('group'),
            'sort': request.GET.get('sort', '-updated_at'),
        },
    }
    return render(request, 'notes/note_list.html', context)


@login_required
def note_detail(request, slug):
    """View a single note."""
    note = get_object_or_404(Note, slug=slug)
    
    # Increment view count
    note.view_count += 1
    note.save(update_fields=['view_count'])
    
    time_entries = note.time_entries.all()[:10]
    related_notes = note.get_related_notes(limit=5)
    versions = note.versions.all()[:5]
    
    context = {
        'note': note,
        'time_entries': time_entries,
        'time_entry_form': TimeEntryForm(),
        'related_notes': related_notes,
        'versions': versions,
    }
    return render(request, 'notes/note_detail.html', context)


@login_required
def note_create(request):
    """Create a new note."""
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save()
            messages.success(request, f'Note "{note.title}" created successfully!')
            return redirect('note_detail', slug=note.slug)
    else:
        # Pre-select group if passed in URL
        initial = {}
        group_id = request.GET.get('group')
        if group_id:
            initial['group'] = group_id
        form = NoteForm(initial=initial)
    
    context = {
        'form': form,
        'action': 'Create',
    }
    return render(request, 'notes/note_form.html', context)


@login_required
def note_edit(request, slug):
    """Edit an existing note."""
    note = get_object_or_404(Note, slug=slug)
    prefs = get_user_preferences(request.user)
    
    # Store original content for version comparison
    original_content = note.content
    original_title = note.title
    
    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            # Create version if content changed and auto-save is enabled
            if prefs.auto_save_versions and (original_content != form.cleaned_data['content'] or original_title != form.cleaned_data['title']):
                note.create_version(change_description='Auto-saved before edit')
            
            note = form.save()
            messages.success(request, f'Note "{note.title}" updated successfully!')
            return redirect('note_detail', slug=note.slug)
    else:
        form = NoteForm(instance=note)
    
    context = {
        'form': form,
        'note': note,
        'action': 'Edit',
    }
    return render(request, 'notes/note_form.html', context)


@login_required
def note_delete(request, slug):
    """Delete a note."""
    note = get_object_or_404(Note, slug=slug)
    
    if request.method == 'POST':
        action = request.POST.get('action', 'delete')
        
        if action == 'archive':
            note.is_archived = True
            note.save()
            messages.info(request, f'Note "{note.title}" archived.')
        else:
            title = note.title
            note.delete()
            messages.success(request, f'Note "{title}" deleted permanently.')
        
        return redirect('note_list')
    
    context = {
        'note': note,
    }
    return render(request, 'notes/note_confirm_delete.html', context)


@login_required
def note_restore(request, slug):
    """Restore an archived note."""
    note = get_object_or_404(Note, slug=slug, is_archived=True)
    note.is_archived = False
    note.save()
    messages.success(request, f'Note "{note.title}" restored.')
    return redirect('note_detail', slug=note.slug)


@login_required
def note_toggle_pin(request, slug):
    """Toggle pin status of a note."""
    note = get_object_or_404(Note, slug=slug)
    note.is_pinned = not note.is_pinned
    note.save()
    
    status = 'pinned' if note.is_pinned else 'unpinned'
    messages.success(request, f'Note "{note.title}" {status}.')
    
    # Return JSON for AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'is_pinned': note.is_pinned})
    
    return redirect(request.META.get('HTTP_REFERER', 'note_list'))


# Time Entry Views
@login_required
def add_time_entry(request, slug):
    """Add a time entry to a note."""
    note = get_object_or_404(Note, slug=slug)
    
    if request.method == 'POST':
        form = TimeEntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.note = note
            entry.save()
            messages.success(request, f'Time entry added: {entry.formatted_duration}')
    
    return redirect('note_detail', slug=note.slug)


# Tag Views
@login_required
def tag_list(request):
    """List all tags."""
    tags = Tag.objects.annotate(
        usage_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('name')
    
    context = {
        'tags': tags,
    }
    return render(request, 'notes/tag_list.html', context)


@login_required
def notes_by_tag(request, slug):
    """List notes filtered by a specific tag."""
    tag = get_object_or_404(Tag, slug=slug)
    
    queryset = Note.objects.filter(tags=tag, is_archived=False)
    queryset = apply_filters(queryset, request)
    
    prefs = get_user_preferences(request.user)
    paginator = Paginator(queryset, prefs.notes_per_page)
    page = request.GET.get('page', 1)
    notes = paginator.get_page(page)
    
    context = {
        'tag': tag,
        'notes': notes,
        'search_form': SearchForm(),
    }
    return render(request, 'notes/notes_by_tag.html', context)


@login_required
def tag_create(request):
    """Create a new tag."""
    if request.method == 'POST':
        form = TagForm(request.POST)
        if form.is_valid():
            tag = form.save()
            messages.success(request, f'Tag "{tag.name}" created.')
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'success',
                    'id': tag.id,
                    'name': tag.name,
                    'slug': tag.slug,
                })
            
            return redirect('tag_list')
    else:
        form = TagForm()
    
    context = {
        'form': form,
        'action': 'Create',
    }
    return render(request, 'notes/tag_form.html', context)


@login_required
def tag_edit(request, slug):
    """Edit an existing tag."""
    tag = get_object_or_404(Tag, slug=slug)
    
    if request.method == 'POST':
        form = TagForm(request.POST, instance=tag)
        if form.is_valid():
            tag = form.save()
            messages.success(request, f'Tag "{tag.name}" updated.')
            return redirect('tag_list')
    else:
        form = TagForm(instance=tag)
    
    context = {
        'form': form,
        'tag': tag,
        'action': 'Edit',
    }
    return render(request, 'notes/tag_form.html', context)


@login_required
def tag_delete(request, slug):
    """Delete a tag."""
    tag = get_object_or_404(Tag, slug=slug)
    
    if request.method == 'POST':
        name = tag.name
        tag.delete()
        messages.success(request, f'Tag "{name}" deleted.')
        return redirect('tag_list')
    
    context = {
        'tag': tag,
    }
    return render(request, 'notes/tag_confirm_delete.html', context)


# Group Views
@login_required
def group_list(request):
    """List all groups."""
    groups = Group.objects.annotate(
        usage_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('order', 'name')
    
    context = {
        'groups': groups,
    }
    return render(request, 'notes/group_list.html', context)


@login_required
def notes_by_group(request, slug):
    """List notes filtered by a specific group."""
    group = get_object_or_404(Group, slug=slug)
    
    queryset = Note.objects.filter(group=group, is_archived=False)
    queryset = apply_filters(queryset, request)
    
    prefs = get_user_preferences(request.user)
    paginator = Paginator(queryset, prefs.notes_per_page)
    page = request.GET.get('page', 1)
    notes = paginator.get_page(page)
    
    context = {
        'group': group,
        'notes': notes,
        'search_form': SearchForm(),
    }
    return render(request, 'notes/notes_by_group.html', context)


@login_required
def group_create(request):
    """Create a new group."""
    if request.method == 'POST':
        form = GroupForm(request.POST)
        if form.is_valid():
            group = form.save()
            messages.success(request, f'Group "{group.name}" created.')
            return redirect('group_list')
    else:
        form = GroupForm()
    
    context = {
        'form': form,
        'action': 'Create',
    }
    return render(request, 'notes/group_form.html', context)


@login_required
def group_edit(request, slug):
    """Edit an existing group."""
    group = get_object_or_404(Group, slug=slug)
    
    if request.method == 'POST':
        form = GroupForm(request.POST, instance=group)
        if form.is_valid():
            group = form.save()
            messages.success(request, f'Group "{group.name}" updated.')
            return redirect('group_list')
    else:
        form = GroupForm(instance=group)
    
    context = {
        'form': form,
        'group': group,
        'action': 'Edit',
    }
    return render(request, 'notes/group_form.html', context)


@login_required
def group_delete(request, slug):
    """Delete a group."""
    group = get_object_or_404(Group, slug=slug)
    
    if request.method == 'POST':
        name = group.name
        group.delete()
        messages.success(request, f'Group "{name}" deleted.')
        return redirect('group_list')
    
    context = {
        'group': group,
    }
    return render(request, 'notes/group_confirm_delete.html', context)


# Settings Views
@login_required
def settings_view(request):
    """User settings and preferences."""
    prefs = get_user_preferences(request.user)
    
    if request.method == 'POST':
        form = UserPreferencesForm(request.POST, instance=prefs)
        if form.is_valid():
            form.save()
            messages.success(request, 'Settings saved.')
            return redirect('settings')
    else:
        form = UserPreferencesForm(instance=prefs)
    
    context = {
        'form': form,
        'preferences': prefs,
    }
    return render(request, 'notes/settings.html', context)


@login_required
def toggle_dark_mode(request):
    """Toggle dark mode preference."""
    prefs = get_user_preferences(request.user)
    prefs.dark_mode = not prefs.dark_mode
    prefs.save()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'dark_mode': prefs.dark_mode})
    
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


# Archive View
@login_required
def archive_view(request):
    """View archived notes."""
    queryset = Note.objects.filter(is_archived=True).order_by('-updated_at')
    
    prefs = get_user_preferences(request.user)
    paginator = Paginator(queryset, prefs.notes_per_page)
    page = request.GET.get('page', 1)
    notes = paginator.get_page(page)
    
    context = {
        'notes': notes,
        'is_archive': True,
    }
    return render(request, 'notes/archive.html', context)


# Search API (for AJAX suggestions)
@login_required
def search_suggestions(request):
    """Return search suggestions for AJAX requests."""
    q = request.GET.get('q', '').strip()
    
    if len(q) < 2:
        return JsonResponse({'suggestions': []})
    
    notes = Note.objects.filter(
        Q(title__icontains=q) | Q(content__icontains=q),
        is_archived=False
    ).values('title', 'slug')[:10]
    
    tags = Tag.objects.filter(name__icontains=q).values('name', 'slug')[:5]
    
    suggestions = {
        'notes': list(notes),
        'tags': list(tags),
    }
    
    return JsonResponse(suggestions)


# ============== NEW FEATURES ==============

# Favorites View
@login_required
def favorites_view(request):
    """View all favorite notes."""
    prefs = get_user_preferences(request.user)
    queryset = Note.objects.filter(is_favorite=True, is_archived=False).order_by('-updated_at')
    
    paginator = Paginator(queryset, prefs.notes_per_page)
    page = request.GET.get('page', 1)
    notes = paginator.get_page(page)
    
    context = {
        'notes': notes,
        'page_title': 'Favorite Notes',
    }
    return render(request, 'notes/favorites.html', context)


@login_required
def note_toggle_favorite(request, slug):
    """Toggle favorite status of a note."""
    note = get_object_or_404(Note, slug=slug)
    note.is_favorite = not note.is_favorite
    note.save()
    
    status = 'added to' if note.is_favorite else 'removed from'
    messages.success(request, f'Note "{note.title}" {status} favorites.')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'is_favorite': note.is_favorite})
    
    return redirect(request.META.get('HTTP_REFERER', 'note_list'))


# Duplicate Note
@login_required
def note_duplicate(request, slug):
    """Create a duplicate of an existing note."""
    original_note = get_object_or_404(Note, slug=slug)
    
    # Create duplicate
    new_note = Note.objects.create(
        title=f"{original_note.title} (Copy)",
        content=original_note.content,
        group=original_note.group,
        is_pinned=False,
        is_favorite=False,
    )
    
    # Copy tags
    new_note.tags.set(original_note.tags.all())
    
    messages.success(request, f'Note "{original_note.title}" duplicated successfully!')
    return redirect('note_edit', slug=new_note.slug)


# Export Notes
@login_required
def note_export(request, slug, format='md'):
    """Export a single note in various formats."""
    note = get_object_or_404(Note, slug=slug)
    
    if format == 'json':
        data = {
            'title': note.title,
            'content': note.content,
            'group': note.group.name if note.group else None,
            'tags': list(note.tags.values_list('name', flat=True)),
            'created_at': note.created_at.isoformat(),
            'updated_at': note.updated_at.isoformat(),
            'is_pinned': note.is_pinned,
            'is_favorite': note.is_favorite,
        }
        response = HttpResponse(
            json.dumps(data, indent=2),
            content_type='application/json'
        )
        response['Content-Disposition'] = f'attachment; filename="{note.slug}.json"'
    else:  # Default to markdown
        content = f"# {note.title}\n\n"
        if note.group:
            content += f"**Group:** {note.group.name}\n\n"
        if note.tags.exists():
            tags = ', '.join(tag.name for tag in note.tags.all())
            content += f"**Tags:** {tags}\n\n"
        content += f"---\n\n{note.content}\n\n---\n\n"
        content += f"*Created: {note.created_at.strftime('%Y-%m-%d %H:%M')}*\n"
        content += f"*Updated: {note.updated_at.strftime('%Y-%m-%d %H:%M')}*\n"
        
        response = HttpResponse(content, content_type='text/markdown')
        response['Content-Disposition'] = f'attachment; filename="{note.slug}.md"'
    
    return response


@login_required
def export_all_notes(request):
    """Export all notes as JSON."""
    notes = Note.objects.filter(is_archived=False)
    
    data = {
        'exported_at': timezone.now().isoformat(),
        'total_notes': notes.count(),
        'notes': []
    }
    
    for note in notes:
        data['notes'].append({
            'title': note.title,
            'slug': note.slug,
            'content': note.content,
            'group': note.group.name if note.group else None,
            'tags': list(note.tags.values_list('name', flat=True)),
            'created_at': note.created_at.isoformat(),
            'updated_at': note.updated_at.isoformat(),
            'is_pinned': note.is_pinned,
            'is_favorite': note.is_favorite,
        })
    
    response = HttpResponse(
        json.dumps(data, indent=2),
        content_type='application/json'
    )
    response['Content-Disposition'] = 'attachment; filename="all_notes_export.json"'
    return response


# Version History
@login_required
def note_versions(request, slug):
    """View version history of a note."""
    note = get_object_or_404(Note, slug=slug)
    versions = note.versions.all()
    
    context = {
        'note': note,
        'versions': versions,
    }
    return render(request, 'notes/note_versions.html', context)


@login_required
def note_version_detail(request, slug, version_id):
    """View a specific version of a note."""
    note = get_object_or_404(Note, slug=slug)
    version = get_object_or_404(NoteVersion, id=version_id, note=note)
    
    context = {
        'note': note,
        'version': version,
    }
    return render(request, 'notes/note_version_detail.html', context)


@login_required
@require_POST
def note_version_restore(request, slug, version_id):
    """Restore a note to a specific version."""
    note = get_object_or_404(Note, slug=slug)
    version = get_object_or_404(NoteVersion, id=version_id, note=note)
    
    # Create a version of current state before restoring
    note.create_version(change_description='Before restoring to earlier version')
    
    # Restore
    version.restore()
    
    messages.success(request, f'Note restored to version from {version.created_at.strftime("%Y-%m-%d %H:%M")}')
    return redirect('note_detail', slug=note.slug)


# Quick Notes
@login_required
@require_POST
def quick_note_create(request):
    """Create a quick note."""
    form = QuickNoteForm(request.POST)
    if form.is_valid():
        quick_note = form.save()
        messages.success(request, 'Quick note captured!')
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'id': quick_note.id,
                'content': quick_note.content[:50],
            })
    else:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'error', 'errors': form.errors}, status=400)
    
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


@login_required
def quick_note_list(request):
    """List all unconverted quick notes."""
    quick_notes = QuickNote.objects.filter(is_converted=False)
    
    context = {
        'quick_notes': quick_notes,
        'quick_note_form': QuickNoteForm(),
    }
    return render(request, 'notes/quick_note_list.html', context)


@login_required
def quick_note_convert(request, pk):
    """Convert a quick note to a full note."""
    quick_note = get_object_or_404(QuickNote, pk=pk, is_converted=False)
    
    if request.method == 'POST':
        title = request.POST.get('title', '')
        group_id = request.POST.get('group')
        group = Group.objects.get(id=group_id) if group_id else None
        
        note = quick_note.convert_to_note(title=title, group=group)
        messages.success(request, f'Quick note converted to "{note.title}"')
        return redirect('note_edit', slug=note.slug)
    
    context = {
        'quick_note': quick_note,
        'groups': Group.objects.all(),
    }
    return render(request, 'notes/quick_note_convert.html', context)


@login_required
@require_POST
def quick_note_delete(request, pk):
    """Delete a quick note."""
    quick_note = get_object_or_404(QuickNote, pk=pk)
    quick_note.delete()
    messages.success(request, 'Quick note deleted.')
    return redirect(request.META.get('HTTP_REFERER', 'quick_note_list'))


# Bulk Operations
@login_required
@require_POST
def bulk_operations(request):
    """Handle bulk operations on notes."""
    action = request.POST.get('action')
    note_ids = request.POST.getlist('note_ids')
    
    if not note_ids:
        messages.warning(request, 'No notes selected.')
        return redirect(request.META.get('HTTP_REFERER', 'note_list'))
    
    notes = Note.objects.filter(id__in=note_ids)
    count = notes.count()
    
    if action == 'archive':
        notes.update(is_archived=True)
        messages.success(request, f'{count} note(s) archived.')
    
    elif action == 'unarchive':
        notes.update(is_archived=False)
        messages.success(request, f'{count} note(s) restored from archive.')
    
    elif action == 'delete':
        notes.delete()
        messages.success(request, f'{count} note(s) permanently deleted.')
    
    elif action == 'favorite':
        notes.update(is_favorite=True)
        messages.success(request, f'{count} note(s) added to favorites.')
    
    elif action == 'unfavorite':
        notes.update(is_favorite=False)
        messages.success(request, f'{count} note(s) removed from favorites.')
    
    elif action == 'pin':
        notes.update(is_pinned=True)
        messages.success(request, f'{count} note(s) pinned.')
    
    elif action == 'unpin':
        notes.update(is_pinned=False)
        messages.success(request, f'{count} note(s) unpinned.')
    
    elif action == 'add_tag':
        tag_id = request.POST.get('tag_id')
        if tag_id:
            tag = get_object_or_404(Tag, id=tag_id)
            for note in notes:
                note.tags.add(tag)
            messages.success(request, f'Tag "{tag.name}" added to {count} note(s).')
    
    elif action == 'remove_tag':
        tag_id = request.POST.get('tag_id')
        if tag_id:
            tag = get_object_or_404(Tag, id=tag_id)
            for note in notes:
                note.tags.remove(tag)
            messages.success(request, f'Tag "{tag.name}" removed from {count} note(s).')
    
    elif action == 'move_to_group':
        group_id = request.POST.get('group_id')
        group = Group.objects.get(id=group_id) if group_id else None
        notes.update(group=group)
        group_name = group.name if group else 'No Group'
        messages.success(request, f'{count} note(s) moved to "{group_name}".')
    
    return redirect(request.META.get('HTTP_REFERER', 'note_list'))


# Statistics View
@login_required
def statistics_view(request):
    """View detailed statistics about notes."""
    # Basic counts
    total_notes = Note.objects.count()
    active_notes = Note.objects.filter(is_archived=False).count()
    archived_notes = Note.objects.filter(is_archived=True).count()
    pinned_notes = Note.objects.filter(is_pinned=True, is_archived=False).count()
    favorite_notes = Note.objects.filter(is_favorite=True, is_archived=False).count()
    
    # Tags and groups
    total_tags = Tag.objects.count()
    total_groups = Group.objects.count()
    
    # Time tracking
    total_time = TimeEntry.objects.aggregate(total=Sum('duration_minutes'))['total'] or 0
    
    # Word count stats
    notes = Note.objects.filter(is_archived=False)
    total_words = sum(note.word_count for note in notes)
    avg_words = total_words // active_notes if active_notes > 0 else 0
    
    # Notes over time (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    notes_by_day = Note.objects.filter(
        created_at__gte=thirty_days_ago
    ).extra(
        select={'day': 'date(created_at)'}
    ).values('day').annotate(count=Count('id')).order_by('day')
    
    # Most viewed notes
    most_viewed = Note.objects.filter(is_archived=False).order_by('-view_count')[:10]
    
    # Most tagged notes
    most_tagged = Note.objects.filter(is_archived=False).annotate(
        tag_count=Count('tags')
    ).order_by('-tag_count')[:10]
    
    # Tag usage
    tag_usage = Tag.objects.annotate(
        usage_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('-usage_count')[:15]
    
    # Group distribution
    group_distribution = Group.objects.annotate(
        note_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('-note_count')
    
    context = {
        'total_notes': total_notes,
        'active_notes': active_notes,
        'archived_notes': archived_notes,
        'pinned_notes': pinned_notes,
        'favorite_notes': favorite_notes,
        'total_tags': total_tags,
        'total_groups': total_groups,
        'total_time_hours': total_time // 60,
        'total_time_minutes': total_time % 60,
        'total_words': total_words,
        'avg_words': avg_words,
        'notes_by_day': list(notes_by_day),
        'most_viewed': most_viewed,
        'most_tagged': most_tagged,
        'tag_usage': tag_usage,
        'group_distribution': group_distribution,
    }
    return render(request, 'notes/statistics.html', context)


# Create Version Manually
@login_required
@require_POST
def note_create_version(request, slug):
    """Manually create a version snapshot of a note."""
    note = get_object_or_404(Note, slug=slug)
    description = request.POST.get('description', 'Manual snapshot')
    
    note.create_version(change_description=description)
    messages.success(request, 'Version snapshot created.')
    
    return redirect('note_detail', slug=note.slug)


# ============ File Attachment Views ============

@login_required
@require_POST
def attachment_upload(request, slug):
    """Upload a file attachment to a note."""
    note = get_object_or_404(Note, slug=slug)
    form = FileAttachmentForm(request.POST, request.FILES)
    
    if form.is_valid():
        uploaded_file = request.FILES['file']
        description = form.cleaned_data.get('description', '')
        
        try:
            attachment = FileAttachment.create_from_file(
                note=note,
                uploaded_file=uploaded_file,
                description=description
            )
            messages.success(request, f'File "{attachment.filename}" uploaded successfully.')
        except ValueError as e:
            messages.error(request, str(e))
    else:
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f'{error}')
    
    return redirect('note_detail', slug=note.slug)


@login_required
def attachment_download(request, pk):
    """Download a file attachment."""
    attachment = get_object_or_404(FileAttachment, pk=pk)
    
    # Get the file content (decoded from base64)
    file_content = attachment.get_file_content()
    
    # Create response with proper content type
    response = HttpResponse(file_content, content_type=attachment.mime_type)
    response['Content-Disposition'] = f'attachment; filename="{attachment.filename}"'
    response['Content-Length'] = len(file_content)
    
    return response


@login_required
@require_POST
def attachment_delete(request, pk):
    """Delete a file attachment."""
    attachment = get_object_or_404(FileAttachment, pk=pk)
    note_slug = attachment.note.slug
    filename = attachment.filename
    
    attachment.delete()
    messages.success(request, f'File "{filename}" deleted successfully.')
    
    return redirect('note_detail', slug=note_slug)


# ============ Note Reader/Viewer ============

@login_required
def note_reader(request, slug):
    """
    Full-screen reading view for notes with navigation.
    Supports sorting by: created date, updated date, title, tags, group
    """
    note = get_object_or_404(Note, slug=slug)
    
    # Increment view count
    note.view_count += 1
    note.save(update_fields=['view_count'])
    
    # Get sorting/navigation preferences from URL params
    sort_by = request.GET.get('sort', 'created_at')  # Default: created date
    sort_order = request.GET.get('order', 'desc')  # Default: newest first
    filter_tag = request.GET.get('tag', None)
    filter_group = request.GET.get('group', None)
    
    # Build queryset for navigation
    notes_qs = Note.objects.filter(is_archived=False)
    
    # Apply tag filter if specified
    if filter_tag:
        notes_qs = notes_qs.filter(tags__slug=filter_tag)
    
    # Apply group filter if specified
    if filter_group:
        notes_qs = notes_qs.filter(group__slug=filter_group)
    
    # Apply sorting
    sort_fields = {
        'created_at': 'created_at',
        'updated_at': 'updated_at',
        'title': 'title',
        'view_count': 'view_count',
    }
    sort_field = sort_fields.get(sort_by, 'created_at')
    if sort_order == 'desc':
        sort_field = f'-{sort_field}'
    
    notes_list = list(notes_qs.order_by(sort_field).values_list('slug', flat=True))
    
    # Find current position and get prev/next
    try:
        current_index = notes_list.index(note.slug)
    except ValueError:
        current_index = 0
    
    prev_note = None
    next_note = None
    
    if current_index > 0:
        prev_slug = notes_list[current_index - 1]
        prev_note = Note.objects.get(slug=prev_slug)
    
    if current_index < len(notes_list) - 1:
        next_slug = notes_list[current_index + 1]
        next_note = Note.objects.get(slug=next_slug)
    
    # Get all tags and groups for filter dropdowns
    all_tags = Tag.objects.annotate(note_count=Count('notes')).filter(note_count__gt=0)
    all_groups = Group.objects.annotate(note_count=Count('notes')).filter(note_count__gt=0)
    
    # Build navigation URL params
    nav_params = []
    if sort_by != 'created_at':
        nav_params.append(f'sort={sort_by}')
    if sort_order != 'desc':
        nav_params.append(f'order={sort_order}')
    if filter_tag:
        nav_params.append(f'tag={filter_tag}')
    if filter_group:
        nav_params.append(f'group={filter_group}')
    nav_query = '&'.join(nav_params)
    if nav_query:
        nav_query = '?' + nav_query
    
    context = {
        'note': note,
        'prev_note': prev_note,
        'next_note': next_note,
        'current_index': current_index + 1,
        'total_notes': len(notes_list),
        'sort_by': sort_by,
        'sort_order': sort_order,
        'filter_tag': filter_tag,
        'filter_group': filter_group,
        'all_tags': all_tags,
        'all_groups': all_groups,
        'nav_query': nav_query,
    }
    return render(request, 'notes/note_reader.html', context)

