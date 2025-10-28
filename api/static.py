import os
from django.http import HttpResponse, Http404
from django.conf import settings
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_http_methods
import mimetypes

@require_http_methods(["GET"])
@cache_control(max_age=31536000)  # Cache for 1 year
def serve_static(request, path):
    """
    Serve static files for Vercel deployment.
    This handles static file serving when WhiteNoise isn't sufficient.
    """
    # Construct the full path to the static file
    static_root = settings.STATIC_ROOT
    full_path = os.path.join(static_root, path)
    
    # Security check - ensure the path is within static_root
    if not os.path.commonpath([static_root, full_path]) == static_root:
        raise Http404("File not found")
    
    # Check if file exists
    if not os.path.exists(full_path) or not os.path.isfile(full_path):
        raise Http404("File not found")
    
    # Determine content type
    content_type, _ = mimetypes.guess_type(full_path)
    if content_type is None:
        content_type = 'application/octet-stream'
    
    # Read and serve the file
    try:
        with open(full_path, 'rb') as f:
            content = f.read()
        
        response = HttpResponse(content, content_type=content_type)
        response['Content-Length'] = len(content)
        return response
    except IOError:
        raise Http404("File not found")
