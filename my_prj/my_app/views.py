from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
import requests
from .models import Book, BorrowRecord
from django.utils import timezone
from datetime import timedelta, datetime

def index(request):
    return render(request, 'my_app/index.html')

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully. You can now log in.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'my_app/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('welcome')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'my_app/login.html', {'form': form})

@login_required(login_url='login')
def welcome(request):
    return render(request, 'my_app/welcome.html')

@login_required(login_url='login')
def browse_books(request):
    api_url = "https://openlibrary.org/works/OL45804W/editions.json"
    try:
        response = requests.get(api_url)
        data = response.json()
        entries = data.get('entries', [])
        
        books = []
        for entry in entries:
            # Get first author key if available
            authors_list = entry.get('authors', [])
            author_name = "Unknown"
            if authors_list:
                author_key = authors_list[0].get('key', '')
                author_name = author_key.split('/')[-1] if author_key else "Unknown"

            books.append({
                'title': entry.get('title'),
                'author': author_name,
                'isbn': entry.get('isbn_13', [None])[0] or entry.get('isbn_10', [None])[0],
                'cover_id': entry.get('covers', [None])[0],
                'key': entry.get('key', '').split('/')[-1]
            })
    except Exception as e:
        print(f"API Error: {e}")
        books = []
        messages.error(request, "Could not fetch books from API.")
    
    return render(request, 'my_app/browse.html', {'books': books})

@login_required(login_url='login')
def add_book(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        author = request.POST.get('author')
        isbn = request.POST.get('isbn')
        cover_id = request.POST.get('cover_id')
        
        if not title:
            messages.error(request, "Title is required.")
            return redirect('add_book_manual')

        Book.objects.create(
            user=request.user,
            title=title,
            author=author,
            isbn=isbn,
            cover_id=cover_id
        )
        messages.success(request, f'"{title}" added successfully!')
        return redirect('my_collection')
    
    return render(request, 'my_app/add_book.html')

@login_required(login_url='login')
def edit_book(request, book_id):
    try:
        book = Book.objects.get(id=book_id, user=request.user)
    except Book.DoesNotExist:
        messages.error(request, "Book not found.")
        return redirect('my_collection')

    if request.method == 'POST':
        book.title = request.POST.get('title')
        book.author = request.POST.get('author')
        book.isbn = request.POST.get('isbn')
        book.cover_id = request.POST.get('cover_id')
        book.save()
        messages.success(request, f'"{book.title}" updated successfully!')
        return redirect('my_collection')

    return render(request, 'my_app/edit_book.html', {'book': book})

@login_required(login_url='login')
def my_collection(request):
    books = Book.objects.filter(user=request.user).order_by('-added_at')
    return render(request, 'my_app/collection.html', {'books': books})

@login_required(login_url='login')
def remove_book(request, book_id):
    try:
        book = Book.objects.get(id=book_id, user=request.user)
        title = book.title
        book.delete()
        messages.success(request, f'"{title}" removed from collection.')
    except Book.DoesNotExist:
        messages.error(request, 'Book not found.')
    return redirect('my_collection')

def logout_view(request):
    logout(request)
    return redirect('index')

@login_required(login_url='login')
def borrow_list(request):
    current_date = timezone.now().date()
    borrows = BorrowRecord.objects.filter(user=request.user, is_returned=False)
    
    # Update fine amounts for overdue books before display
    for borrow in borrows:
        if borrow.due_date and current_date > borrow.due_date:
            days_late = (current_date - borrow.due_date).days
            borrow.fine_amount = days_late * 10.00
            borrow.save()
            
    borrows = borrows.order_by('-borrow_date', '-borrow_time')
    return render(request, 'my_app/borrow_list.html', {
        'borrows': borrows,
        'current_date': current_date
    })

@login_required(login_url='login')
def return_list(request):
    returns = BorrowRecord.objects.filter(user=request.user, is_returned=True).order_by('-return_date', '-return_time')
    return render(request, 'my_app/return_list.html', {'returns': returns})

@login_required(login_url='login')
def borrow_book(request, book_id=None):
    books = Book.objects.filter(user=request.user)
    selected_book = None
    if book_id:
        selected_book = Book.objects.filter(id=book_id, user=request.user).first()

    if request.method == 'POST':
        book_id = request.POST.get('book_id')
        borrower_name = request.POST.get('borrower_name')
        borrow_date = request.POST.get('borrow_date')
        borrow_time = request.POST.get('borrow_time')
        rental_price = request.POST.get('rental_price', 0.00)
        
        book = Book.objects.get(id=book_id, user=request.user)
        # Default due date to 14 days from borrow date
        b_date = datetime.strptime(borrow_date, '%Y-%m-%d').date()
        due_date = b_date + timedelta(days=14)

        BorrowRecord.objects.create(
            user=request.user,
            book=book,
            borrower_name=borrower_name,
            borrow_date=borrow_date,
            borrow_time=borrow_time,
            due_date=due_date,
            rental_price=rental_price
        )
        messages.success(request, f'Book "{book.title}" borrowed by {borrower_name}.')
        return redirect('borrow_list')

    return render(request, 'my_app/borrow_form.html', {
        'books': books,
        'selected_book': selected_book,
        'current_date': timezone.now().date(),
        'current_time': timezone.now().time().strftime('%H:%M')
    })

@login_required(login_url='login')
def return_book(request, borrow_id):
    borrow = BorrowRecord.objects.get(id=borrow_id, user=request.user)
    
    if request.method == 'POST':
        return_date = request.POST.get('return_date')
        return_time = request.POST.get('return_time')
        
        borrow.return_date = return_date
        borrow.return_time = return_time
        borrow.is_returned = True
        
        # Calculate fine
        r_date = datetime.strptime(return_date, '%Y-%m-%d').date()
        if borrow.due_date and r_date > borrow.due_date:
            days_late = (r_date - borrow.due_date).days
            borrow.fine_amount = days_late * 10.00 # 10.00 per day
        else:
            borrow.fine_amount = 0.00

        borrow.save()
        
        fine_msg = f" Fine charged: ${borrow.fine_amount}." if borrow.fine_amount > 0 else " No fine charged."
        messages.success(request, f'Book "{borrow.book.title}" returned by {borrow.borrower_name}.{fine_msg}')
        return redirect('borrow_list')

    return render(request, 'my_app/return_form.html', {
        'borrow': borrow,
        'current_date': timezone.now().date(),
        'current_time': timezone.now().time().strftime('%H:%M')
    })

@login_required(login_url='login')
def pay_fine(request, borrow_id):
    borrow = BorrowRecord.objects.get(id=borrow_id, user=request.user)
    if borrow.fine_amount > 0:
        borrow.is_fine_paid = True
        borrow.save()
        messages.success(request, f'Fine of ${borrow.fine_amount} for "{borrow.book.title}" has been paid.')
    return redirect('return_list')
