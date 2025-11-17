from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']

class Tag(models.Model):
    name = models.CharField(max_length=30, unique=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    cover_url = models.URLField(blank=True)
    genres = models.ManyToManyField(Genre, related_name='books', blank=True)
    tags = models.ManyToManyField(Tag, related_name='books', blank=True)
    publication_year = models.PositiveIntegerField(null=True, blank=True)
    
    def average_rating(self):
        reviews = self.reviews.all()
        if not reviews:
            return 0
        return round(sum(r.rating for r in reviews) / reviews.count(), 1)

    def __str__(self):
        return f"{self.title} by {self.author}"

    class Meta:
        ordering = ['-id']


class Review(models.Model):
    book = models.ForeignKey(Book, related_name='reviews', on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name='reviews', on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.book.title} ({self.rating})"


class ReadingList(models.Model):
    user = models.ForeignKey(User, related_name='reading_lists', on_delete=models.CASCADE)
    name = models.CharField(max_length=100, default='My Reading List')
    books = models.ManyToManyField(Book, related_name='in_reading_lists', blank=True)

    def __str__(self):
        return f"{self.name} ({self.user.username})"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    following = models.ManyToManyField(User, related_name='followers', blank=True)

    def __str__(self):
        return f"Profile: {self.user.username}"


class UserBookStatus(models.Model):
    TO_READ = 'to_read'
    READING = 'reading'
    READ = 'read'
    STATUS_CHOICES = [
        (TO_READ, 'To Read'),
        (READING, 'Reading'),
        (READ, 'Read'),
    ]

    user = models.ForeignKey(User, related_name='book_statuses', on_delete=models.CASCADE)
    book = models.ForeignKey(Book, related_name='user_statuses', on_delete=models.CASCADE)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'book')

    def __str__(self):
        return f"{self.user.username} - {self.book.title}: {self.status}"
