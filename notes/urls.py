"""
URL configuration for Notes app.
"""

from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    
    # Dual Password Authentication
    path('dual-login/', views.dual_login_step1, name='dual_login_step1'),
    path('dual-login/step2/', views.dual_login_step2, name='dual_login_step2'),
    
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Notes
    path('notes/', views.note_list, name='note_list'),
    path('notes/new/', views.note_create, name='note_create'),
    path('notes/<slug:slug>/', views.note_detail, name='note_detail'),
    path('notes/<slug:slug>/edit/', views.note_edit, name='note_edit'),
    path('notes/<slug:slug>/delete/', views.note_delete, name='note_delete'),
    path('notes/<slug:slug>/restore/', views.note_restore, name='note_restore'),
    path('notes/<slug:slug>/toggle-pin/', views.note_toggle_pin, name='note_toggle_pin'),
    path('notes/<slug:slug>/toggle-favorite/', views.note_toggle_favorite, name='note_toggle_favorite'),
    path('notes/<slug:slug>/add-time/', views.add_time_entry, name='add_time_entry'),
    path('notes/<slug:slug>/duplicate/', views.note_duplicate, name='note_duplicate'),
    path('notes/<slug:slug>/export/<str:format>/', views.note_export, name='note_export'),
    path('notes/<slug:slug>/versions/', views.note_versions, name='note_versions'),
    path('notes/<slug:slug>/versions/<int:version_id>/', views.note_version_detail, name='note_version_detail'),
    path('notes/<slug:slug>/versions/<int:version_id>/restore/', views.note_version_restore, name='note_version_restore'),
    path('notes/<slug:slug>/create-version/', views.note_create_version, name='note_create_version'),
    path('notes/<slug:slug>/read/', views.note_reader, name='note_reader'),
    
    # Favorites
    path('favorites/', views.favorites_view, name='favorites'),
    
    # Tags
    path('tags/', views.tag_list, name='tag_list'),
    path('tags/new/', views.tag_create, name='tag_create'),
    path('tags/<slug:slug>/', views.notes_by_tag, name='notes_by_tag'),
    path('tags/<slug:slug>/edit/', views.tag_edit, name='tag_edit'),
    path('tags/<slug:slug>/delete/', views.tag_delete, name='tag_delete'),
    
    # Groups
    path('groups/', views.group_list, name='group_list'),
    path('groups/new/', views.group_create, name='group_create'),
    path('groups/<slug:slug>/', views.notes_by_group, name='notes_by_group'),
    path('groups/<slug:slug>/edit/', views.group_edit, name='group_edit'),
    path('groups/<slug:slug>/delete/', views.group_delete, name='group_delete'),
    
    # Quick Notes
    path('quick-notes/', views.quick_note_list, name='quick_note_list'),
    path('quick-notes/create/', views.quick_note_create, name='quick_note_create'),
    path('quick-notes/<int:pk>/convert/', views.quick_note_convert, name='quick_note_convert'),
    path('quick-notes/<int:pk>/delete/', views.quick_note_delete, name='quick_note_delete'),
    
    # Settings
    path('settings/', views.settings_view, name='settings'),
    path('toggle-dark-mode/', views.toggle_dark_mode, name='toggle_dark_mode'),
    
    # Archive
    path('archive/', views.archive_view, name='archive'),
    
    # Statistics
    path('statistics/', views.statistics_view, name='statistics'),
    
    # Bulk Operations
    path('bulk-operations/', views.bulk_operations, name='bulk_operations'),
    
    # Export
    path('export-all/', views.export_all_notes, name='export_all_notes'),
    
    # File Attachments
    path('notes/<slug:slug>/upload/', views.attachment_upload, name='attachment_upload'),
    path('attachments/<int:pk>/download/', views.attachment_download, name='attachment_download'),
    path('attachments/<int:pk>/delete/', views.attachment_delete, name='attachment_delete'),
    
    # API
    path('api/search/', views.search_suggestions, name='search_suggestions'),
]
