from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required 
from django.contrib import messages
from django.db import models
from .models import Book, Review, ReadingList, Profile, UserBookStatus
from .forms import SignUpForm, ReviewForm, BookForm


def home(request):
    # Get books with reviews having 4 or more stars
    highly_rated_books = Book.objects.filter(
        reviews__rating__gte=4
    ).distinct().annotate(
        avg_rating=models.Avg('reviews__rating'),
        review_count=models.Count('reviews')
    ).filter(
        review_count__gte=1  # At least one review
    ).order_by('-avg_rating')[:6]

    # Get user's reading list if authenticated
    user_reading_list = None
    if request.user.is_authenticated:
        user_reading_list, _ = ReadingList.objects.get_or_create(user=request.user, name='My Reading List')
        
    return render(request, 'reviews/home.html', {
        'recommended_books': highly_rated_books,
        'min_rating': 4,
        'user_reading_list': user_reading_list
    })


def book_list(request):
    query = request.GET.get('q', '').strip()
    books = Book.objects.all()
    
    if query:
        books = books.filter(
            models.Q(title__icontains=query) |
            models.Q(author__icontains=query) |
            models.Q(description__icontains=query)
        )
    
    user_reading_list = None
    if request.user.is_authenticated:
        user_reading_list, _ = ReadingList.objects.get_or_create(user=request.user, name='My Reading List')
    
    return render(request, 'reviews/book_list.html', {
        'books': books,
        'user_reading_list': user_reading_list,
        'query': query
    })


@login_required
def dashboard(request):
    try:
        reading = Book.objects.filter(
            user_statuses__user=request.user,
            user_statuses__status=UserBookStatus.READING
        ).distinct()
        to_read = Book.objects.filter(
            user_statuses__user=request.user,
            user_statuses__status=UserBookStatus.TO_READ
        ).distinct()
        read = Book.objects.filter(
            user_statuses__user=request.user,
            user_statuses__status=UserBookStatus.READ
        ).distinct()
    except Exception as e:
        messages.error(request, f"Error loading dashboard: {str(e)}")
        reading = []
        to_read = []
        read = []

    return render(request, 'reviews/dashboard.html', {
        'reading_books': reading,
        'to_read_books': to_read,
        'read_books': read,
        'user': request.user  # Add user to context for template
    })


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    reviews = book.reviews.select_related('user').all().order_by('-created_at')
    form = ReviewForm()

    # get user's status if authenticated
    user_status = None
    in_list = False
    if request.user.is_authenticated:
        try:
            user_status = UserBookStatus.objects.get(user=request.user, book=book).status
        except UserBookStatus.DoesNotExist:
            user_status = None
        rl, _ = ReadingList.objects.get_or_create(user=request.user, name='My Reading List')
        in_list = book in rl.books.all()

    if request.method == 'POST' and 'review_submit' in request.POST:
        if not request.user.is_authenticated:
            messages.error(request, 'You must be logged in to add a review.')
            return redirect('login')
        form = ReviewForm(request.POST)
        if form.is_valid():
            rev = form.save(commit=False)
            rev.user = request.user
            rev.book = book
            rev.save()
            messages.success(request, 'Review added!')
            return redirect('book_detail', pk=book.pk)

    return render(request, 'reviews/book_detail.html', {'book': book, 'reviews': reviews, 'form': form, 'user_status': user_status, 'in_list': in_list})


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account was created.')
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'reviews/signup.html', {'form': form})


@login_required
def my_reading_list(request):
    # get or create a default reading list
    rl, _ = ReadingList.objects.get_or_create(user=request.user, name='My Reading List')
    if request.method == 'POST':
        book_id = request.POST.get('book_id')
        if book_id:
            book = get_object_or_404(Book, pk=book_id)
            if book in rl.books.all():
                rl.books.remove(book)
                messages.info(request, f'Removed "{book.title}" from your reading list.')
            else:
                rl.books.add(book)
                messages.success(request, f'Added "{book.title}" to your reading list.')
            return redirect('my_reading_list')

    return render(request, 'reviews/reading_list.html', {'reading_list': rl})


@login_required
def toggle_reading_list(request, pk):
    book = get_object_or_404(Book, pk=pk)
    rl, _ = ReadingList.objects.get_or_create(user=request.user, name='My Reading List')
    if book in rl.books.all():
        rl.books.remove(book)
        messages.info(request, f'Removed "{book.title}" from your reading list.')
    else:
        rl.books.add(book)
        messages.success(request, f'Added "{book.title}" to your reading list.')
    
    # Return to previous page if specified
    next_url = request.POST.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('book_detail', pk=pk)


@login_required
def set_status(request, pk):
    book = get_object_or_404(Book, pk=pk)
    status = request.POST.get('status')
    if status not in dict(UserBookStatus.STATUS_CHOICES):
        messages.error(request, 'Invalid status')
        return redirect('book_detail', pk=pk)
    obj, _ = UserBookStatus.objects.update_or_create(user=request.user, book=book, defaults={'status': status})
    messages.success(request, f'Status set to {dict(UserBookStatus.STATUS_CHOICES).get(status)}')
    return redirect('book_detail', pk=pk)


@login_required
def follow_user(request, user_id):
    # toggle follow
    target = get_object_or_404(Profile, user__id=user_id)
    profile = request.user.profile
    if target.user in profile.following.all():
        profile.following.remove(target.user)
        messages.info(request, f'Unfollowed {target.user.username}')
    else:
        profile.following.add(target.user)
        messages.success(request, f'Now following {target.user.username}')
    return redirect('profile', user_id=user_id)


def profile_view(request, user_id):
    user_profile = get_object_or_404(Profile, user__id=user_id)
    reading_lists = ReadingList.objects.filter(user=user_profile.user)
    return render(request, 'reviews/profile.html', {'user_profile': user_profile, 'reading_lists': reading_lists})


@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(request, 'Book added successfully!')
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm()
    return render(request, 'reviews/book_form.html', {'form': form, 'title': 'Add Book'})

@login_required
def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated successfully!')
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'reviews/book_form.html', {'form': form, 'title': 'Edit Book'})
