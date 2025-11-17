from django.apps import AppConfig


class ReviewsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'reviews'

    def ready(self):
        # import signals to ensure they are registered
        try:
            import reviews.signals  # noqa: F401
        except Exception:
            pass
