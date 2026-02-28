from django.urls import path

from .views import (
    AuthorListCreateAPIView, 
    AuthorDetailAPIView,
    BookListCreateAPIView,
    BookDetailAPIView,
    BookStatsAPIView
)


urlpatterns = [
    path(
        "api/authors/",
        AuthorListCreateAPIView.as_view()
    ),
    path(
        "api/authors/<int:pk>/",
        AuthorDetailAPIView.as_view()
    ),
    path(
        "api/books/",
        BookListCreateAPIView.as_view()
    ),
    path(
        "api/books/<int:pk>/",
        BookDetailAPIView.as_view()
    ),
    path(
        "api/books/stats/",
        BookStatsAPIView.as_view()
    ),
]
