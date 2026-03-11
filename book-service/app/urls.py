from django.urls import path
from . import views

urlpatterns = [
    path('books/', views.BookListCreate.as_view()),
    path('books/<int:pk>/', views.BookDetail.as_view()),
    path('books/<int:pk>/stock/', views.BookStockUpdate.as_view()),
    path('books/<int:pk>/approve/', views.BookApprove.as_view()),
]
