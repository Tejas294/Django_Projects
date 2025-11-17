from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Review, Book, Tag, Genre


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5}),
            'comment': forms.Textarea(attrs={'rows': 3}),
        }


class BookForm(forms.ModelForm):
    tags = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter tags separated by commas'
        }),
        help_text='Enter tags separated by commas (e.g., fantasy, adventure, mystery)'
    )
    
    genres_input = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter genres separated by commas'
        }),
        help_text='Enter genres separated by commas (e.g., Fiction, Mystery, Science Fiction)'
    )

    class Meta:
        model = Book
        fields = ('title', 'author', 'description', 'cover_url', 'publication_year')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'author': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-input'}),
            'cover_url': forms.URLInput(attrs={
                'placeholder': 'https://example.com/book-cover.jpg (optional)',
                'class': 'form-input'
            }),
            'publication_year': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': 1800,
                'max': 2030,
                'placeholder': 'Year of publication'
            })
        }
        help_texts = {
            'cover_url': 'Enter a URL to the book cover image (optional)',
            'genres': 'Select one or more genres (hold Ctrl/Cmd to select multiple)',
            'publication_year': 'Enter the year the book was published',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = kwargs.get('instance')
        if instance:
            # Pre-populate genres_input with existing genres
            self.initial['genres_input'] = ', '.join(genre.name for genre in instance.genres.all())

    def clean_tags(self):
        tags_str = self.cleaned_data.get('tags', '')
        if not tags_str:
            return []
        
        # Split tags and clean them
        tags = [tag.strip().lower() for tag in tags_str.split(',') if tag.strip()]
        # Remove duplicates while preserving order
        return list(dict.fromkeys(tags))
        
    def clean_genres_input(self):
        genres_str = self.cleaned_data.get('genres_input', '')
        if not genres_str:
            return []
            
        # Split genres and clean them
        genres = [genre.strip().lower() for genre in genres_str.split(',') if genre.strip()]
        # Remove duplicates while preserving order
        return list(dict.fromkeys(genres))

    def save(self, commit=True):
        book = super().save(commit=commit)
        if commit:
            # Handle tags
            tags = self.cleaned_data.get('tags', [])
            book.tags.clear()
            for tag_name in tags:
                tag, _ = Tag.objects.get_or_create(name=tag_name)
                book.tags.add(tag)
                
            # Handle genres
            genres = self.cleaned_data.get('genres_input', [])
            book.genres.clear()
            for genre_name in genres:
                genre, _ = Genre.objects.get_or_create(name=genre_name)
                book.genres.add(genre)
        return book

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        author = cleaned_data.get('author')
        
        if title and author:
            # Case-insensitive search for similar books
            similar_books = Book.objects.filter(
                title__iexact=title,
                author__iexact=author
            )
            
            # If this is an edit (instance exists), exclude the current book
            if self.instance.pk:
                similar_books = similar_books.exclude(pk=self.instance.pk)
            
            if similar_books.exists():
                raise forms.ValidationError(
                    f'A book titled "{title}" by {author} already exists. '
                    'Please check if it\'s the same book before adding.'
                )
        
        return cleaned_data
