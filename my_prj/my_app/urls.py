from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('welcome/', views.welcome, name='welcome'),
    path('logout/', views.logout_view, name='logout'),
    path('browse/', views.browse_books, name='browse_books'),
    path('add/', views.add_book, name='add_book'),
    path('add-manual/', views.add_book, name='add_book_manual'),
    path('collection/', views.my_collection, name='my_collection'),
    path('edit/<int:book_id>/', views.edit_book, name='edit_book'),
    path('remove/<int:book_id>/', views.remove_book, name='remove_book'),
    path('borrows/', views.borrow_list, name='borrow_list'),
    path('borrow/', views.borrow_book, name='borrow_book'),
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book_with_id'),
    path('return/<int:borrow_id>/', views.return_book, name='return_book'),
    path('returns/', views.return_list, name='return_list'),
    path('pay-fine/<int:borrow_id>/', views.pay_fine, name='pay_fine'),
]
