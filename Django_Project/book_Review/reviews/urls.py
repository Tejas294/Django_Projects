from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('books/', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/<int:pk>/toggle-list/', views.toggle_reading_list, name='toggle_reading_list'),
    path('books/<int:pk>/set-status/', views.set_status, name='set_status'),
    path('signup/', views.signup, name='signup'),
    path('reading-list/', views.my_reading_list, name='my_reading_list'),
    path('profile/<int:user_id>/', views.profile_view, name='profile'),
    path('profile/<int:user_id>/follow/', views.follow_user, name='follow_user'),
    path('books/add/', views.add_book, name='add_book'),
    path('books/<int:pk>/edit/', views.edit_book, name='edit_book'),
]
