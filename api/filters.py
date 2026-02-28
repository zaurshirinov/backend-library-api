from rest_framework.exceptions import ValidationError
from decimal import Decimal, InvalidOperation
from django.db import DataError

def filter_books(queryset, params):
    year = params.get("year")
    search = params.get("search")
    author_id = params.get("author_id")
    min_price = params.get("min_price")
    max_price = params.get("max_price")
    is_available = params.get("is_available")

    ordering = params.get("ordering")


    if author_id:
        try:
            author_value = int(author_id)
            queryset = queryset.filter(author_id=author_value)
        except ValueError:
            raise ValidationError({"author_id": "Must be a valid integer."})

    if is_available:
        value = is_available.lower()
        if value == "true":
            queryset = queryset.filter(is_available=True)
        elif value == "false":
            queryset = queryset.filter(is_available=False)

    if min_price:
        try:
            value = Decimal(min_price)
            queryset = queryset.filter(price__gte=value)
        except (InvalidOperation, DataError, OverflowError):
            raise ValidationError({"min_price": "Must be a valid number."})

    if max_price:
        try:
            value = Decimal(max_price)
            queryset = queryset.filter(price__lte=value)
        except (InvalidOperation, DataError, OverflowError):
            raise ValidationError({"max_price": "Must be a valid number."})

    if year and year.isdigit():
        year_value = int(year)
        if 1 <= year_value <= 9999:
            queryset = queryset.filter(published_date__year=year_value)
        
    if search:
        queryset = queryset.filter(title__icontains=search)

    
    allowed_ordering = [
        "price",
        "published_date",
        "created_at",
        "pages",
    ]

    if ordering:
        clean_field = ordering.lstrip("-")

        if clean_field in allowed_ordering:
            queryset = queryset.order_by(ordering)
   
    return queryset


def filter_authors(queryset, params):
    country = params.get("country")
    birth_year = params.get("birth_year")
    ordering = params.get("ordering")

    if country:
        queryset = queryset.filter(country__iexact=country)

    if birth_year and birth_year.isdigit():
        birth_year_value = int(birth_year)
        if 1<= birth_year_value <= 9999:
            queryset = queryset.filter(birth_date__year=birth_year_value)

    allowed_ordering = [
        "last_name",
        "created_at",
        "birth_date",
    ]

    if ordering:
        clean_field = ordering.lstrip("-")
        if clean_field in allowed_ordering:
            queryset = queryset.order_by(ordering)

    return queryset
