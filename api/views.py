from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db.models import Count, Avg, Q
from django.core.cache import cache

from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer
from .filters import filter_books, filter_authors
from .paginations import AuthorPaginator, BookPaginator


class AuthorListCreateAPIView(APIView):
    def get(self, request):
        authors = Author.objects.all()
        author_queryset = filter_authors(authors, request.query_params)

        paginator = AuthorPaginator()
        paginated_queryset = paginator.paginate_queryset(author_queryset, request)

        serializer = AuthorSerializer(paginated_queryset, many=True)
        return paginator.get_paginated_response(serializer.data)
    
    def post(self, request):
        serializer = AuthorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class AuthorDetailAPIView(APIView):
    def get_object(self, pk):
        return get_object_or_404(Author, pk=pk)
    
    def get(self, request, pk):
        author = self.get_object(pk)
        serializer = AuthorSerializer(author)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request, pk):
        author = self.get_object(pk)
        serializer = AuthorSerializer(author, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        author = self.get_object(pk)
        author.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    
class BookListCreateAPIView(APIView):
    def get(self, request):
        cache_key = f"books_list_{request.get_full_path()}"

        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)
        
        books = Book.objects.select_related("author").all()
        book_queryset = filter_books(books, request.query_params)

        paginator = BookPaginator()
        paginated_queryset = paginator.paginate_queryset(book_queryset, request)

        serializer = BookSerializer(paginated_queryset, many=True)
        
        cache.set(cache_key, serializer.data, timeout=60)
        return paginator.get_paginated_response(serializer.data)
    
    def post(self, request):
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            cache.clear()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class BookDetailAPIView(APIView):
    def get_object(self, pk):
        return get_object_or_404(Book, pk=pk)
    
    def get(self, request, pk):
        book = self.get_object(pk)
        serializer = BookSerializer(book)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request, pk):
        book = self.get_object(pk)
        serializer = BookSerializer(book, data=request.data)
        if serializer.is_valid():
            serializer.save()
            cache.clear()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        book = self.get_object(pk)
        book.delete()
        cache.clear()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookStatsAPIView(APIView):
    def get(self, request):
        stats = Book.objects.aggregate(
            total_books=Count("id"),
            available_books=Count("id", filter=Q(is_available=True)),
            average_price=Avg("price")
        )

        return Response(stats)
    