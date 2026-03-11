from django.urls import path
from . import views

urlpatterns = [
    path('catalog/', views.CatalogList.as_view()),
    path('catalog/search/', views.CatalogSearch.as_view()),
    path('catalog/<int:pk>/', views.CatalogDetail.as_view()),
]
