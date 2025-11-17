from django.core.management.base import BaseCommand
from reviews.models import Book


SAMPLE_BOOKS = [
    {
        'title': "To Kill a Mockingbird",
        'author': "Harper Lee",
        'description': "A classic novel about justice and childhood in the American South.",
        'cover_url': ''
    },
    {
        'title': "1984",
        'author': "George Orwell",
        'description': "A dystopian novel about totalitarianism and surveillance.",
        'cover_url': ''
    },
    {
        'title': "Pride and Prejudice",
        'author': "Jane Austen",
        'description': "A romantic novel that also critiques social class and manners.",
        'cover_url': ''
    },
    {
        'title': "Harry Potter and the Sorcerer's Stone",
        'author': "J.K. Rowling",
        'description': "The first book in the Harry Potter series introducing Hogwarts.",
        'cover_url': ''
    },
    {
        'title': "The Hobbit",
        'author': "J.R.R. Tolkien",
        'description': "A fantasy adventure that precedes the Lord of the Rings.",
        'cover_url': ''
    },
    {
        'title': "The Great Gatsby",
        'author': "F. Scott Fitzgerald",
        'description': "A story of the Jazz Age, love, and the American dream.",
        'cover_url': ''
    },
]


class Command(BaseCommand):
    help = 'Populate the database with a few popular sample books'

    def handle(self, *args, **options):
        created = 0
        for b in SAMPLE_BOOKS:
            obj, was_created = Book.objects.get_or_create(title=b['title'], defaults={
                'author': b['author'],
                'description': b['description'],
                'cover_url': b.get('cover_url', ''),
            })
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Done. Created {created} books (if they didn't exist)."))
