"""
Custom middleware for Personal Notes application.
"""

from django.utils.cache import add_never_cache_headers


class NoCacheMiddleware:
    """
    Middleware to prevent browser caching of authenticated pages.
    This ensures that after logout, pressing the back button 
    won't show cached pages.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Add no-cache headers to all authenticated pages
        if request.user.is_authenticated:
            add_never_cache_headers(response)
        
        # Also add no-cache to all non-static responses
        if not request.path.startswith('/static/'):
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate, private'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        
        return response
