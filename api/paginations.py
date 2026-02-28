from rest_framework.pagination import PageNumberPagination


class AuthorPaginator(PageNumberPagination):
    page_size = 10


class BookPaginator(PageNumberPagination):
    page_size = 10
    