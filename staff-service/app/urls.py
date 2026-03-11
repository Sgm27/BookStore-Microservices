from django.urls import path
from . import views

urlpatterns = [
    path('staff/', views.StaffListCreate.as_view()),
    path('staff/<int:pk>/', views.StaffDetail.as_view()),
]
