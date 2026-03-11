from django.urls import path
from . import views

urlpatterns = [
    path('carts/', views.CartCreate.as_view()),
    path('carts/<int:customer_id>/', views.CartDetail.as_view()),
    path('carts/<int:customer_id>/items/', views.CartItemAdd.as_view()),
    path('carts/<int:customer_id>/items/<int:item_id>/', views.CartItemUpdate.as_view()),
    path('carts/<int:customer_id>/clear/', views.CartItemsClear.as_view()),
]
