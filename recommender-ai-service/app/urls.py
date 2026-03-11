from django.urls import path
from . import views

urlpatterns = [
    path('recommendations/<int:customer_id>/', views.Recommendations.as_view()),
]
