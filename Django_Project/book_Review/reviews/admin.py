from django.contrib import admin
from .models import Book, Review, ReadingList, Profile, UserBookStatus, Genre, Tag


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'publication_year', 'get_genres', 'average_rating')
    list_filter = ('genres', 'publication_year')
    search_fields = ('title', 'author', 'description')
    filter_horizontal = ('genres', 'tags')
    
    def get_genres(self, obj):
        return ", ".join([genre.name for genre in obj.genres.all()])
    get_genres.short_description = 'Genres'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'rating', 'created_at')


@admin.register(ReadingList)
class ReadingListAdmin(admin.ModelAdmin):
    list_display = ('name', 'user')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user',)


@admin.register(UserBookStatus)
class UserBookStatusAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'status', 'updated_at')

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_books_count')
    search_fields = ('name',)
    
    def get_books_count(self, obj):
        return obj.books.count()
    get_books_count.short_description = 'Books'

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_books_count')
    search_fields = ('name',)
    
    def get_books_count(self, obj):
        return obj.books.count()
    get_books_count.short_description = 'Books'
