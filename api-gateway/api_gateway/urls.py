from django.contrib import admin
from django.urls import path, include, re_path
from app.views import serve_static

urlpatterns = [
    path('admin/', admin.site.urls),
    re_path(r'^static/(?P<path>.*)$', serve_static),
    path('', include('app.urls')),
]
