from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from .models import Book, Review
from .forms import BookForm, ReviewForm

def book_list(request):
    books = Book.objects.all()
    return render(request, "books/book_list.html", {"books": books})

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    reviews = book.reviews.all()
    return render(request, "books/book_detail.html", {"book": book, "reviews": reviews})

@login_required
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("book_list")
    else:
        form = BookForm()
    return render(request, "books/book_form.html", {"form": form})

@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = BookForm(request.POST or None, instance=book)
    if form.is_valid():
        form.save()
        return redirect("book_detail", pk=book.pk)
    return render(request, "books/book_form.html", {"form": form})

@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        book.delete()
        return redirect("book_list")
    return render(request, "books/book_confirm_delete.html", {"book": book})

@login_required
def add_review(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)

    try:
        review = Review.objects.get(user=request.user, book=book)
    except Review.DoesNotExist:
        review = None

    if request.method == "POST":
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            new_review = form.save(commit=False)
            new_review.user = request.user
            new_review.book = book
            new_review.save()
            return redirect("book_detail", pk=book.pk)
    else:
        form = ReviewForm(instance=review)

    return render(request, "books/review_form.html", {"form": form, "book": book})

def recommendations(request, pk):
    book = get_object_or_404(Book, pk=pk)
    # Simple collaborative filter: users who liked this book
    users = Review.objects.filter(book=book, rating__gte=4).values_list("user", flat=True)
    recommended = Book.objects.filter(
        reviews__user__in=users, reviews__rating__gte=4
    ).exclude(pk=book.pk).annotate(
        score=Count("reviews", filter=Q(reviews__user__in=users, reviews__rating__gte=4))
    ).order_by("-score").distinct()[:5]
    return render(request, "books/recommendations.html", {"book": book, "recommended": recommended})
