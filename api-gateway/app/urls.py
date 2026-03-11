from django.urls import path, re_path
from . import views

urlpatterns = [
    path('health/', views.HealthCheck.as_view()),
    re_path(r'^api/(?P<path>.+)$', views.GatewayProxy.as_view()),
]
