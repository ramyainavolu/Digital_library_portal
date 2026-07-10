import datetime

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Profile(models.Model):
    """Extra signup fields (phone number) attached to Django's built-in User."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    phone_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"Profile of {self.user.username}"


class Author(models.Model):
    name = models.CharField(max_length=200)
    biography = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Book(models.Model):
    GENRE_CHOICES = [
        ("Fiction", "Fiction"),
        ("Non-Fiction", "Non-Fiction"),
        ("Science", "Science"),
        ("Technology", "Technology"),
        ("History", "History"),
        ("Biography", "Biography"),
        ("Fantasy", "Fantasy"),
        ("Mystery", "Mystery"),
        ("Romance", "Romance"),
        ("Self-Help", "Self-Help"),
        ("Poetry", "Poetry"),
        ("Children", "Children"),
    ]

    title = models.CharField(max_length=255)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="books")
    isbn = models.CharField(max_length=20, unique=True)
    genre = models.CharField(max_length=50, choices=GENRE_CHOICES, default="Fiction")
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)
    cover_image_url = models.URLField(max_length=500, blank=True)
    added_date = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-added_date"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("book_detail", args=[self.pk])

    @property
    def is_available(self):
        return self.available_copies > 0

    @property
    def author_biography(self):
        return self.author.biography


class Member(models.Model):
    member_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)
    joined_date = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.member_id})"

    @property
    def borrowed_books_count(self):
        return self.circulation_records.filter(status="Issued").count()


class Favourite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favourites")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="favourited_by")
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "book")

    def __str__(self):
        return f"{self.user.username} ❤ {self.book.title}"


class CirculationRecord(models.Model):
    STATUS_CHOICES = [
        ("Issued", "Issued"),
        ("Returned", "Returned"),
        ("Overdue", "Overdue"),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="circulation_records")
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="circulation_records")
    issue_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    fine = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Issued")

    class Meta:
        ordering = ["-issue_date"]

    def __str__(self):
        return f"{self.book.title} -> {self.member.name} ({self.status})"

    def calculate_fine(self, on_date=None):
        """Calculate late fine (Rs.10/day) based on the given date (defaults to today)."""
        on_date = on_date or timezone.localdate()
        if on_date > self.due_date:
            late_days = (on_date - self.due_date).days
            return late_days * settings.LATE_FINE_PER_DAY
        return 0

    @property
    def is_overdue(self):
        return self.status == "Issued" and timezone.localdate() > self.due_date

    @property
    def display_status(self):
        if self.status == "Issued" and self.is_overdue:
            return "Overdue"
        return self.status
