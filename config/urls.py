from django.contrib import admin
from django.urls import include, path

from studio import public_views
from studio.urls import localized_urls

urlpatterns = [
    path("admin/", admin.site.urls),
    path("robots.txt", public_views.robots),
    path("sitemap.xml", public_views.sitemap),
    path("en/", include((localized_urls("en"), "en"))),
    path("", include((localized_urls("de"), "de"))),
]
