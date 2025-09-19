from django.urls import path
from . import views

urlpatterns = [
    path("", views.book_list, name="book_list"),
    path("book/add/", views.book_create, name="book_create"),
    path("book/<int:pk>/", views.book_detail, name="book_detail"),
    path("book/<int:pk>/edit/", views.book_update, name="book_update"),
    path("book/<int:pk>/delete/", views.book_delete, name="book_delete"),
    path("book/<int:book_pk>/review/", views.add_review, name="add_review"),
    path("book/<int:pk>/recommendations/", views.recommendations, name="recommendations"),
]
