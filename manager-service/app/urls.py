from django.urls import path
from . import views

urlpatterns = [
    path('managers/', views.ManagerListCreate.as_view()),
    path('managers/staff/', views.ManagerStaffList.as_view()),
    path('managers/staff/<int:pk>/', views.ManagerStaffDelete.as_view()),
    path('managers/books/', views.ManagerBookList.as_view()),
    path('managers/books/<int:pk>/', views.ManagerBookDelete.as_view()),
    path('managers/books/<int:pk>/approve/', views.ManagerBookApprove.as_view()),
]
