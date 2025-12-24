"""
Admin configuration for Personal Notes application.
"""

from django.contrib import admin
from .models import Note, Tag, Group, TimeEntry, UserPreferences, NoteVersion, QuickNote


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'color', 'order', 'note_count', 'created_at']
    list_editable = ['order', 'color']
    search_fields = ['name', 'description']
    ordering = ['order', 'name']
    prepopulated_fields = {'slug': ('name',)}
    
    def note_count(self, obj):
        return obj.notes.filter(is_archived=False).count()
    note_count.short_description = 'Notes'


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'note_count', 'created_at']
    list_editable = ['color']
    search_fields = ['name']
    ordering = ['name']
    prepopulated_fields = {'slug': ('name',)}
    
    def note_count(self, obj):
        return obj.notes.filter(is_archived=False).count()
    note_count.short_description = 'Notes'


class TimeEntryInline(admin.TabularInline):
    model = TimeEntry
    extra = 0
    readonly_fields = ['logged_at']


class NoteVersionInline(admin.TabularInline):
    model = NoteVersion
    extra = 0
    readonly_fields = ['title', 'change_description', 'created_at']
    fields = ['title', 'change_description', 'created_at']
    can_delete = False
    max_num = 0


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ['title', 'group', 'is_pinned', 'is_favorite', 'is_archived', 'view_count', 'word_count', 'created_at', 'updated_at']
    list_filter = ['group', 'is_pinned', 'is_favorite', 'is_archived', 'tags', 'created_at']
    search_fields = ['title', 'content']
    ordering = ['-updated_at']
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ['tags']
    date_hierarchy = 'created_at'
    inlines = [TimeEntryInline, NoteVersionInline]
    
    list_editable = ['is_pinned', 'is_favorite', 'is_archived', 'group']
    
    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'content')
        }),
        ('Organization', {
            'fields': ('group', 'tags')
        }),
        ('Status', {
            'fields': ('is_pinned', 'is_favorite', 'is_archived', 'view_count')
        }),
    )
    readonly_fields = ['view_count']
    
    def word_count(self, obj):
        return len(obj.content.split())
    word_count.short_description = 'Words'


@admin.register(TimeEntry)
class TimeEntryAdmin(admin.ModelAdmin):
    list_display = ['note', 'duration_minutes', 'description', 'logged_at']
    list_filter = ['logged_at', 'note__group']
    search_fields = ['note__title', 'description']
    ordering = ['-logged_at']
    raw_id_fields = ['note']


@admin.register(NoteVersion)
class NoteVersionAdmin(admin.ModelAdmin):
    list_display = ['note', 'title', 'change_description', 'created_at']
    list_filter = ['created_at']
    search_fields = ['note__title', 'title', 'change_description']
    ordering = ['-created_at']
    raw_id_fields = ['note']
    readonly_fields = ['note', 'title', 'content', 'change_description', 'created_at']


@admin.register(QuickNote)
class QuickNoteAdmin(admin.ModelAdmin):
    list_display = ['content_preview', 'is_converted', 'created_at']
    list_filter = ['is_converted', 'created_at']
    search_fields = ['content']
    ordering = ['-created_at']
    readonly_fields = ['converted_to_note', 'is_converted']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ['user', 'dark_mode', 'notes_per_page', 'default_sort']
    list_editable = ['dark_mode', 'notes_per_page']


# Customize admin site
admin.site.site_header = 'Personal Notes Admin'
admin.site.site_title = 'Personal Notes'
admin.site.index_title = 'Administration'
