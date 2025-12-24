"""
Forms for Personal Notes application.
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from .models import Note, Tag, Group, TimeEntry, UserPreferences, QuickNote, FileAttachment, MAX_FILE_SIZE


class CustomLoginForm(AuthenticationForm):
    """Custom styled login form."""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Username',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Password',
        })
    )


class NoteForm(forms.ModelForm):
    """Form for creating and editing notes."""
    
    # Custom tag input field
    tag_names = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter tags separated by commas (e.g., python, django, web)',
            'id': 'tag-input',
        }),
        help_text='Separate multiple tags with commas'
    )

    class Meta:
        model = Note
        fields = ['title', 'content', 'group', 'is_pinned']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input form-input-title',
                'placeholder': 'Note title...',
                'autofocus': True,
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Write your note here... (Markdown supported)',
                'rows': 15,
            }),
            'group': forms.Select(attrs={
                'class': 'form-select',
            }),
            'is_pinned': forms.CheckboxInput(attrs={
                'class': 'form-checkbox',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-populate tag_names if editing an existing note
        if self.instance.pk:
            self.fields['tag_names'].initial = ', '.join(
                tag.name for tag in self.instance.tags.all()
            )
        # Make group optional in the form display
        self.fields['group'].empty_label = 'No Group'
        self.fields['group'].required = False

    def save(self, commit=True):
        note = super().save(commit=commit)
        
        if commit:
            # Handle tags
            tag_names = self.cleaned_data.get('tag_names', '')
            if tag_names:
                tag_list = [name.strip().lower() for name in tag_names.split(',') if name.strip()]
                tags = []
                for tag_name in tag_list:
                    tag, created = Tag.objects.get_or_create(
                        name=tag_name,
                        defaults={'slug': tag_name.replace(' ', '-')}
                    )
                    tags.append(tag)
                note.tags.set(tags)
            else:
                note.tags.clear()
        
        return note


class TagForm(forms.ModelForm):
    """Form for creating and editing tags."""
    
    class Meta:
        model = Tag
        fields = ['name', 'color']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Tag name',
            }),
            'color': forms.TextInput(attrs={
                'class': 'form-input form-color',
                'type': 'color',
            }),
        }


class GroupForm(forms.ModelForm):
    """Form for creating and editing groups."""
    
    class Meta:
        model = Group
        fields = ['name', 'description', 'color', 'icon', 'order']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Group name',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Optional description...',
                'rows': 3,
            }),
            'color': forms.TextInput(attrs={
                'class': 'form-input form-color',
                'type': 'color',
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': '📁',
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': 0,
            }),
        }


class TimeEntryForm(forms.ModelForm):
    """Form for logging time spent on a note."""
    
    class Meta:
        model = TimeEntry
        fields = ['duration_minutes', 'description']
        widgets = {
            'duration_minutes': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': 'Minutes',
                'min': 1,
            }),
            'description': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'What did you work on? (optional)',
            }),
        }


class SearchForm(forms.Form):
    """Form for searching notes."""
    
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'search-input',
            'placeholder': 'Search notes...',
            'id': 'search-input',
        })
    )


class FilterForm(forms.Form):
    """Form for filtering notes."""
    
    group = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=False,
        empty_label='All Groups',
        widget=forms.Select(attrs={
            'class': 'form-select filter-select',
        })
    )
    
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={
            'class': 'form-select filter-select',
            'size': 5,
        })
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-input',
            'type': 'date',
        })
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-input',
            'type': 'date',
        })
    )
    
    SORT_CHOICES = [
        ('-updated_at', 'Last Modified'),
        ('-created_at', 'Newest First'),
        ('created_at', 'Oldest First'),
        ('title', 'Title A-Z'),
        ('-title', 'Title Z-A'),
    ]
    
    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        initial='-updated_at',
        widget=forms.Select(attrs={
            'class': 'form-select filter-select',
        })
    )
    
    show_archived = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-checkbox',
        })
    )


class UserPreferencesForm(forms.ModelForm):
    """Form for editing user preferences."""
    
    class Meta:
        model = UserPreferences
        fields = ['dark_mode', 'default_group', 'notes_per_page', 'default_sort', 
                  'show_word_count', 'show_reading_time', 'auto_save_versions']
        widgets = {
            'dark_mode': forms.CheckboxInput(attrs={
                'class': 'form-checkbox',
            }),
            'default_group': forms.Select(attrs={
                'class': 'form-select',
            }),
            'notes_per_page': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': 5,
                'max': 100,
            }),
            'default_sort': forms.Select(attrs={
                'class': 'form-select',
            }),
            'show_word_count': forms.CheckboxInput(attrs={
                'class': 'form-checkbox',
            }),
            'show_reading_time': forms.CheckboxInput(attrs={
                'class': 'form-checkbox',
            }),
            'auto_save_versions': forms.CheckboxInput(attrs={
                'class': 'form-checkbox',
            }),
        }


class QuickNoteForm(forms.ModelForm):
    """Form for creating quick notes."""
    
    class Meta:
        model = QuickNote
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-textarea quick-note-input',
                'placeholder': 'Capture a quick thought...',
                'rows': 3,
            }),
        }


class FileAttachmentForm(forms.Form):
    """Form for uploading file attachments."""
    
    file = forms.FileField(
        widget=forms.FileInput(attrs={
            'class': 'form-input file-input',
            'accept': '*/*',
        }),
        help_text=f'Maximum file size: {MAX_FILE_SIZE // (1024*1024)}MB'
    )
    description = forms.CharField(
        required=False,
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Optional description...',
        })
    )

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            if file.size > MAX_FILE_SIZE:
                raise ValidationError(
                    f'File size cannot exceed {MAX_FILE_SIZE // (1024*1024)}MB. '
                    f'Your file is {file.size / (1024*1024):.2f}MB.'
                )
        return file


class DualPasswordLoginStep1Form(forms.Form):
    """First step of dual password login - username and first password."""
    
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Username',
            'autofocus': True,
        })
    )
    password1 = forms.CharField(
        label='First Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'First Password',
        })
    )


class DualPasswordLoginStep2Form(forms.Form):
    """Second step of dual password login - second password."""
    
    password2 = forms.CharField(
        label='Second Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Second Password',
            'autofocus': True,
        })
    )


class DualPasswordSetupForm(forms.Form):
    """Form for setting up a new dual password user."""
    
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Choose a username',
            'autofocus': True,
        })
    )
    password1 = forms.CharField(
        label='First Password',
        min_length=8,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'First Password (min 8 characters)',
        }),
        help_text='At least 8 characters'
    )
    password1_confirm = forms.CharField(
        label='Confirm First Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Confirm First Password',
        })
    )
    password2 = forms.CharField(
        label='Second Password',
        min_length=8,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Second Password (min 8 characters)',
        }),
        help_text='Must be different from first password'
    )
    password2_confirm = forms.CharField(
        label='Confirm Second Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Confirm Second Password',
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password1_confirm = cleaned_data.get('password1_confirm')
        password2 = cleaned_data.get('password2')
        password2_confirm = cleaned_data.get('password2_confirm')

        if password1 and password1_confirm and password1 != password1_confirm:
            raise ValidationError('First passwords do not match.')
        
        if password2 and password2_confirm and password2 != password2_confirm:
            raise ValidationError('Second passwords do not match.')
        
        if password1 and password2 and password1 == password2:
            raise ValidationError('First and second passwords must be different.')
        
        return cleaned_data
