/**
 * Personal Notes - Main JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initSidebar();
    initDarkMode();
    initMessages();
    initSearch();
    initKeyboardShortcuts();
});

/**
 * Sidebar functionality
 */
function initSidebar() {
    const sidebar = document.getElementById('sidebar');
    const mobileToggle = document.getElementById('mobile-menu-toggle');
    const sidebarToggle = document.getElementById('sidebar-toggle');
    
    // Mobile menu toggle
    if (mobileToggle) {
        mobileToggle.addEventListener('click', function() {
            sidebar.classList.toggle('open');
        });
    }
    
    // Close sidebar when clicking outside on mobile
    document.addEventListener('click', function(e) {
        if (window.innerWidth <= 768) {
            if (!sidebar.contains(e.target) && !mobileToggle.contains(e.target)) {
                sidebar.classList.remove('open');
            }
        }
    });
    
    // Close sidebar on escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && sidebar.classList.contains('open')) {
            sidebar.classList.remove('open');
        }
    });
}

/**
 * Dark mode functionality
 */
function initDarkMode() {
    const toggle = document.getElementById('dark-mode-toggle');
    
    if (toggle) {
        toggle.addEventListener('click', function() {
            // Send request to toggle dark mode
            fetch('/toggle-dark-mode/', {
                method: 'GET',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                }
            })
            .then(response => response.json())
            .then(data => {
                // Toggle the class
                document.body.classList.toggle('dark-mode', data.dark_mode);
                document.documentElement.classList.toggle('dark', data.dark_mode);
                
                // Update toggle icon
                toggle.textContent = data.dark_mode ? '☀️' : '🌙';
            })
            .catch(error => {
                // Fallback: toggle locally
                const isDark = document.body.classList.toggle('dark-mode');
                document.documentElement.classList.toggle('dark', isDark);
                toggle.textContent = isDark ? '☀️' : '🌙';
            });
        });
    }
}

/**
 * Messages auto-dismiss
 */
function initMessages() {
    const messages = document.querySelectorAll('.message[data-auto-dismiss]');
    
    messages.forEach(function(message) {
        // Auto dismiss after 5 seconds
        setTimeout(function() {
            dismissMessage(message);
        }, 5000);
        
        // Close button
        const closeBtn = message.querySelector('.message-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                dismissMessage(message);
            });
        }
    });
}

function dismissMessage(message) {
    message.style.opacity = '0';
    message.style.transform = 'translateY(-10px)';
    setTimeout(function() {
        message.remove();
    }, 300);
}

/**
 * Search functionality
 */
function initSearch() {
    const searchInput = document.getElementById('search-input');
    
    if (searchInput) {
        // Focus search on Ctrl+K or /
        document.addEventListener('keydown', function(e) {
            if ((e.ctrlKey && e.key === 'k') || (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA')) {
                e.preventDefault();
                searchInput.focus();
                searchInput.select();
            }
        });
        
        // Clear search on Escape when focused
        searchInput.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                this.blur();
                this.value = '';
            }
        });
    }
}

/**
 * Keyboard shortcuts
 */
function initKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ignore if typing in input/textarea
        if (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA') {
            return;
        }
        
        // n - New note
        if (e.key === 'n' && !e.ctrlKey && !e.metaKey) {
            window.location.href = '/notes/new/';
        }
        
        // h - Go home (dashboard)
        if (e.key === 'h' && !e.ctrlKey && !e.metaKey) {
            window.location.href = '/';
        }
        
        // g then n - Go to notes
        if (e.key === 'g') {
            window.addEventListener('keydown', function handleG(e2) {
                if (e2.key === 'n') {
                    window.location.href = '/notes/';
                }
                window.removeEventListener('keydown', handleG);
            }, { once: true });
            
            // Remove listener after 1 second
            setTimeout(function() {
                window.removeEventListener('keydown', handleG);
            }, 1000);
        }
    });
}

/**
 * Confirm before leaving page with unsaved changes
 */
function initUnsavedChangesWarning() {
    const forms = document.querySelectorAll('.note-form');
    let formChanged = false;
    
    forms.forEach(function(form) {
        form.addEventListener('change', function() {
            formChanged = true;
        });
        
        form.addEventListener('input', function() {
            formChanged = true;
        });
        
        form.addEventListener('submit', function() {
            formChanged = false;
        });
    });
    
    window.addEventListener('beforeunload', function(e) {
        if (formChanged) {
            e.preventDefault();
            e.returnValue = '';
        }
    });
}

/**
 * Tag autocomplete functionality
 */
function initTagAutocomplete() {
    const tagInput = document.getElementById('tag-input');
    
    if (!tagInput) return;
    
    let timeout;
    
    tagInput.addEventListener('input', function() {
        clearTimeout(timeout);
        const value = this.value;
        const lastComma = value.lastIndexOf(',');
        const currentTag = value.substring(lastComma + 1).trim();
        
        if (currentTag.length < 2) return;
        
        timeout = setTimeout(function() {
            // Could implement AJAX autocomplete here
            // For now, this is a placeholder
        }, 300);
    });
}

/**
 * Copy to clipboard utility
 */
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function() {
            showToast('Copied to clipboard!');
        });
    } else {
        // Fallback for older browsers
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showToast('Copied to clipboard!');
    }
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `message message-${type}`;
    toast.innerHTML = `
        <span class="message-text">${message}</span>
        <button class="message-close">&times;</button>
    `;
    
    const messagesContainer = document.querySelector('.messages') || document.querySelector('.page-content');
    if (messagesContainer) {
        messagesContainer.prepend(toast);
        
        // Close button
        toast.querySelector('.message-close').addEventListener('click', function() {
            dismissMessage(toast);
        });
        
        // Auto dismiss
        setTimeout(function() {
            dismissMessage(toast);
        }, 3000);
    }
}

/**
 * Debounce utility
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = function() {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Format relative time
 */
function formatRelativeTime(date) {
    const now = new Date();
    const diff = now - date;
    const seconds = Math.floor(diff / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);
    
    if (seconds < 60) return 'Just now';
    if (minutes < 60) return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
    if (hours < 24) return `${hours} hour${hours > 1 ? 's' : ''} ago`;
    if (days < 7) return `${days} day${days > 1 ? 's' : ''} ago`;
    
    return date.toLocaleDateString();
}
