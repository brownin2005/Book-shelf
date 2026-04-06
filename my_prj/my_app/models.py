from django.db import models
from django.contrib.auth.models import User

class Book(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='books')
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255, blank=True, null=True)
    isbn = models.CharField(max_length=20, blank=True, null=True)
    cover_id = models.CharField(max_length=50, blank=True, null=True)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class BorrowRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrows')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrow_records')
    borrower_name = models.CharField(max_length=255)
    borrow_date = models.DateField()
    borrow_time = models.TimeField()
    return_date = models.DateField(null=True, blank=True)
    return_time = models.TimeField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    rental_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_returned = models.BooleanField(default=False)
    is_fine_paid = models.BooleanField(default=False)
    
    @property
    def current_fine(self):
        from django.utils import timezone
        if not self.is_returned and self.due_date and timezone.now().date() > self.due_date:
            days_late = (timezone.now().date() - self.due_date).days
            return days_late * 10.00
        return 0.00

    def __str__(self):
        return f"{self.borrower_name} borrowed {self.book.title}"
