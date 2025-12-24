"""
Models for Personal Notes application.
"""

import json
import base64
import mimetypes
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.core.exceptions import ValidationError


# Maximum file size: 5MB
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB in bytes


def validate_file_size(value):
    """Validate that file size doesn't exceed limit."""
    if value.size > MAX_FILE_SIZE:
        raise ValidationError(f'File size cannot exceed {MAX_FILE_SIZE // (1024*1024)}MB. Your file is {value.size / (1024*1024):.2f}MB.')


class Group(models.Model):
    """
    Represents a high-level category for organizing notes.
    Examples: Study, Work, Personal, Ideas, Projects
    """
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#6366f1', help_text='Hex color code')
    icon = models.CharField(max_length=50, default='📁', help_text='Emoji or icon class')
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Group'
        verbose_name_plural = 'Groups'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('notes_by_group', kwargs={'slug': self.slug})

    @property
    def note_count(self):
        return self.notes.filter(is_archived=False).count()


class Tag(models.Model):
    """
    Represents a tag that can be applied to multiple notes.
    Used for fine-grained categorization and searching.
    """
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)
    color = models.CharField(max_length=7, default='#8b5cf6', help_text='Hex color code')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Tag'
        verbose_name_plural = 'Tags'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('notes_by_tag', kwargs={'slug': self.slug})

    @property
    def note_count(self):
        return self.notes.filter(is_archived=False).count()


class Note(models.Model):
    """
    Represents a single note in the personal knowledge base.
    """
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, blank=True)
    content = models.TextField(help_text='Supports Markdown formatting')
    group = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notes'
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name='notes')
    is_pinned = models.BooleanField(default=False, help_text='Pin to top of lists')
    is_archived = models.BooleanField(default=False, help_text='Archive instead of delete')
    is_favorite = models.BooleanField(default=False, help_text='Mark as favorite for quick access')
    view_count = models.PositiveIntegerField(default=0, help_text='Number of times viewed')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-updated_at']
        verbose_name = 'Note'
        verbose_name_plural = 'Notes'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Note.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('note_detail', kwargs={'slug': self.slug})

    @property
    def days_since_created(self):
        """Return the number of days since the note was created."""
        delta = timezone.now() - self.created_at
        return delta.days

    @property
    def days_since_updated(self):
        """Return the number of days since the note was last updated."""
        delta = timezone.now() - self.updated_at
        return delta.days

    @property
    def content_preview(self):
        """Return a truncated preview of the content."""
        if len(self.content) > 200:
            return self.content[:200] + '...'
        return self.content

    @property
    def word_count(self):
        """Return the word count of the content."""
        return len(self.content.split())

    @property
    def reading_time(self):
        """Estimate reading time in minutes (assuming 200 words per minute)."""
        words = self.word_count
        minutes = words // 200
        return max(1, minutes)

    @property
    def total_time_spent(self):
        """Return total time spent on this note in minutes."""
        return sum(entry.duration_minutes for entry in self.time_entries.all())

    def create_version(self, change_description=''):
        """Create a version snapshot of the current note state."""
        NoteVersion.objects.create(
            note=self,
            title=self.title,
            content=self.content,
            change_description=change_description
        )

    def get_related_notes(self, limit=5):
        """Get related notes based on shared tags."""
        if not self.tags.exists():
            return Note.objects.none()
        
        tag_ids = self.tags.values_list('id', flat=True)
        return Note.objects.filter(
            tags__id__in=tag_ids,
            is_archived=False
        ).exclude(pk=self.pk).annotate(
            shared_tags=models.Count('tags', filter=models.Q(tags__id__in=tag_ids))
        ).order_by('-shared_tags', '-updated_at').distinct()[:limit]


class NoteVersion(models.Model):
    """
    Stores version history for notes.
    Allows users to track changes and revert if needed.
    """
    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name='versions'
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    change_description = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Note Version'
        verbose_name_plural = 'Note Versions'

    def __str__(self):
        return f"{self.note.title} - v{self.id} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"

    def restore(self):
        """Restore the note to this version."""
        self.note.title = self.title
        self.note.content = self.content
        self.note.save()


class TimeEntry(models.Model):
    """
    Represents a time tracking entry for a note.
    Useful for tracking study or work time.
    """
    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name='time_entries'
    )
    duration_minutes = models.PositiveIntegerField(help_text='Time spent in minutes')
    description = models.CharField(max_length=200, blank=True)
    logged_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-logged_at']
        verbose_name = 'Time Entry'
        verbose_name_plural = 'Time Entries'

    def __str__(self):
        return f"{self.note.title} - {self.duration_minutes} min"

    @property
    def formatted_duration(self):
        """Return duration in human-readable format."""
        hours = self.duration_minutes // 60
        minutes = self.duration_minutes % 60
        if hours > 0:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"


class UserPreferences(models.Model):
    """
    Stores user preferences for the application.
    Since this is single-user, we'll use the first user.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    dark_mode = models.BooleanField(default=False)
    default_group = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    notes_per_page = models.PositiveIntegerField(default=20)
    
    SORT_CHOICES = [
        ('-updated_at', 'Last Modified'),
        ('-created_at', 'Newest First'),
        ('created_at', 'Oldest First'),
        ('title', 'Title A-Z'),
        ('-title', 'Title Z-A'),
    ]
    default_sort = models.CharField(max_length=20, choices=SORT_CHOICES, default='-updated_at')
    
    # New preferences
    show_word_count = models.BooleanField(default=True, help_text='Show word count on notes')
    show_reading_time = models.BooleanField(default=True, help_text='Show estimated reading time')
    auto_save_versions = models.BooleanField(default=True, help_text='Automatically save versions on edit')
    sidebar_collapsed = models.BooleanField(default=False, help_text='Remember sidebar state')

    class Meta:
        verbose_name = 'User Preferences'
        verbose_name_plural = 'User Preferences'

    def __str__(self):
        return f"Preferences for {self.user.username}"


class QuickNote(models.Model):
    """
    Quick notes for capturing thoughts without full form.
    Can be converted to regular notes later.
    """
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    converted_to_note = models.ForeignKey(
        Note,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='source_quick_notes'
    )
    is_converted = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Quick Note'
        verbose_name_plural = 'Quick Notes'

    def __str__(self):
        preview = self.content[:50] + '...' if len(self.content) > 50 else self.content
        return f"Quick Note: {preview}"

    def convert_to_note(self, title=None, group=None, tags=None):
        """Convert this quick note to a full note."""
        if self.is_converted:
            return self.converted_to_note
        
        # Generate title from content if not provided
        if not title:
            title = self.content[:50].strip()
            if len(self.content) > 50:
                title += '...'
        
        note = Note.objects.create(
            title=title,
            content=self.content,
            group=group
        )
        
        if tags:
            note.tags.set(tags)
        
        self.converted_to_note = note
        self.is_converted = True
        self.save()
        
        return note


class FileAttachment(models.Model):
    """
    Stores file attachments for notes in the database.
    Files are stored as base64-encoded data with a 5MB size limit.
    """
    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name='attachments'
    )
    filename = models.CharField(max_length=255, help_text='Original filename')
    file_data = models.TextField(help_text='Base64-encoded file content')
    mime_type = models.CharField(max_length=100, help_text='MIME type of the file')
    file_size = models.PositiveIntegerField(help_text='File size in bytes')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    description = models.CharField(max_length=255, blank=True, help_text='Optional description')

    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'File Attachment'
        verbose_name_plural = 'File Attachments'

    def __str__(self):
        return f"{self.filename} ({self.formatted_size})"

    @property
    def formatted_size(self):
        """Return human-readable file size."""
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.file_size / (1024 * 1024):.2f} MB"

    @property
    def file_extension(self):
        """Return file extension."""
        if '.' in self.filename:
            return self.filename.rsplit('.', 1)[-1].lower()
        return ''

    @property
    def icon(self):
        """Return appropriate icon based on file type."""
        ext = self.file_extension
        mime = self.mime_type.lower()
        
        if ext in ['pdf']:
            return '📄'
        elif ext in ['doc', 'docx', 'odt', 'rtf']:
            return '📝'
        elif ext in ['xls', 'xlsx', 'csv', 'ods']:
            return '📊'
        elif ext in ['ppt', 'pptx', 'odp']:
            return '📽️'
        elif mime.startswith('image/'):
            return '🖼️'
        elif mime.startswith('video/'):
            return '🎬'
        elif mime.startswith('audio/'):
            return '🎵'
        elif ext in ['zip', 'rar', '7z', 'tar', 'gz']:
            return '📦'
        elif ext in ['py', 'js', 'html', 'css', 'java', 'cpp', 'c', 'h', 'json', 'xml']:
            return '💻'
        elif ext in ['txt', 'md', 'log']:
            return '📃'
        else:
            return '📎'

    @property
    def is_image(self):
        """Check if file is an image that can be displayed inline."""
        return self.mime_type.lower().startswith('image/')

    @classmethod
    def create_from_file(cls, note, uploaded_file):
        """
        Create a FileAttachment from an uploaded file.
        Validates size and encodes content as base64.
        """
        if uploaded_file.size > MAX_FILE_SIZE:
            raise ValidationError(
                f'File size cannot exceed {MAX_FILE_SIZE // (1024*1024)}MB. '
                f'Your file is {uploaded_file.size / (1024*1024):.2f}MB.'
            )
        
        # Read file content and encode as base64
        file_content = uploaded_file.read()
        encoded_content = base64.b64encode(file_content).decode('utf-8')
        
        # Determine MIME type
        mime_type = uploaded_file.content_type
        if not mime_type:
            mime_type, _ = mimetypes.guess_type(uploaded_file.name)
            mime_type = mime_type or 'application/octet-stream'
        
        return cls.objects.create(
            note=note,
            filename=uploaded_file.name,
            file_data=encoded_content,
            mime_type=mime_type,
            file_size=uploaded_file.size,
        )

    def get_file_content(self):
        """Decode and return the file content as bytes."""
        return base64.b64decode(self.file_data)

    def get_data_uri(self):
        """Return data URI for inline display (images)."""
        return f"data:{self.mime_type};base64,{self.file_data}"


class DualPasswordUser(models.Model):
    """
    Dual password authentication system.
    Allows login with two sequential passwords for enhanced security.
    This is separate from Django's built-in superuser authentication.
    """
    username = models.CharField(max_length=150, unique=True)
    password1_hash = models.CharField(max_length=256, help_text='First password hash')
    password2_hash = models.CharField(max_length=256, help_text='Second password hash')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Dual Password User'
        verbose_name_plural = 'Dual Password Users'
    
    def __str__(self):
        return f"DualAuth: {self.username}"
    
    def set_passwords(self, password1, password2):
        """Hash and set both passwords."""
        from django.contrib.auth.hashers import make_password
        self.password1_hash = make_password(password1)
        self.password2_hash = make_password(password2)
    
    def check_password1(self, password):
        """Verify the first password."""
        from django.contrib.auth.hashers import check_password
        return check_password(password, self.password1_hash)
    
    def check_password2(self, password):
        """Verify the second password."""
        from django.contrib.auth.hashers import check_password
        return check_password(password, self.password2_hash)
    
    @classmethod
    def create_user(cls, username, password1, password2):
        """Create a new dual password user."""
        user = cls(username=username)
        user.set_passwords(password1, password2)
        user.save()
        return user
