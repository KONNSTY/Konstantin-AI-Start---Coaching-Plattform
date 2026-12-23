from django.conf import settings
from django.utils import translation


class BrowserPolicy:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        lang = "en" if request.path_info.startswith("/en/") else "de"
        with translation.override(lang):
            response = self.get_response(request)
        response.setdefault("Content-Language", lang)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if not request.path.startswith("/admin/"):
            response.setdefault(
                "Content-Security-Policy",
                (
                    "default-src 'none'; base-uri 'none'; frame-ancestors 'none'; "
                    "form-action 'self'; img-src 'self'; font-src 'self'; "
                    "style-src 'self'; script-src 'self'; connect-src 'self'"
                ),
            )
        if not settings.INDEXABLE or getattr(request, "private_page", False):
            response.setdefault("X-Robots-Tag", "noindex, nofollow")
        return response
