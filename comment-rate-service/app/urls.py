from django.urls import path
from . import views

urlpatterns = [
    path('reviews/', views.ReviewCreate.as_view()),
    path('reviews/book/<int:book_id>/', views.ReviewsByBook.as_view()),
    path('reviews/customer/<int:customer_id>/', views.ReviewsByCustomer.as_view()),
]
