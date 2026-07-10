import io
import json
from collections import Counter

import qrcode

from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import BookForm, IssueBookForm, MemberForm, SignUpForm
from .models import Book, CirculationRecord, Favourite, Member, Profile


# ---------------------------------------------------------------------------
# AUTHENTICATION
# ---------------------------------------------------------------------------

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user, phone_number=form.cleaned_data["phone_number"])
            messages.success(request, "Account created successfully! Please login to continue.")
            return redirect("login")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


# ---------------------------------------------------------------------------
# DASHBOARD HOME
# ---------------------------------------------------------------------------

@login_required
def home_view(request):
    context = {
        "total_books": Book.objects.count(),
        "issued_books": CirculationRecord.objects.filter(status="Issued").count(),
        "returned_books": CirculationRecord.objects.filter(status="Returned").count(),
        "total_members": Member.objects.count(),
            "featured_books": Book.objects.order_by("-added_date")[:6],
        "fav_books": Favourite.objects.filter(user=request.user).select_related("book", "book__author"),
    }
    return render(request, "library/home.html", context)


# ---------------------------------------------------------------------------
# BOOK MANAGEMENT
# ---------------------------------------------------------------------------

@login_required
def book_list_view(request):
    books = Book.objects.select_related("author").all()
    genres = Book.GENRE_CHOICES
    fav_ids = set(Favourite.objects.filter(user=request.user).values_list("book_id", flat=True))
    return render(request, "library/books.html", {"books": books, "genres": genres, "fav_ids": fav_ids})


@login_required
def book_detail_view(request, pk):
    book = get_object_or_404(Book.objects.select_related("author"), pk=pk)
    is_fav = Favourite.objects.filter(user=request.user, book=book).exists()
    return render(request, "library/book_detail.html", {"book": book, "is_fav": is_fav})


@login_required
def add_book_view(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Book added successfully to the catalog!")
            return redirect("books")
    else:
        form = BookForm()
    return render(request, "library/add_book.html", {"form": form})


@login_required
def edit_book_view(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Book updated successfully!")
            return redirect("books")
    else:
        form = BookForm(instance=book)
    return render(request, "library/add_book.html", {"form": form, "editing": True, "book": book})


@login_required
def delete_book_view(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        book.delete()
        messages.success(request, "Book deleted from the catalog.")
    return redirect("books")


# ---------------------------------------------------------------------------
# MEMBER MANAGEMENT
# ---------------------------------------------------------------------------

@login_required
def member_list_view(request):
    members = Member.objects.all()
    return render(request, "library/members.html", {"members": members})


@login_required
def add_member_view(request):
    if request.method == "POST":
        form = MemberForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Member added successfully!")
            return redirect("members")
    else:
        form = MemberForm()
    return render(request, "library/add_member.html", {"form": form})


@login_required
def edit_member_view(request, pk):
    member = get_object_or_404(Member, pk=pk)
    if request.method == "POST":
        form = MemberForm(request.POST, instance=member)
        if form.is_valid():
            form.save()
            messages.success(request, "Member updated successfully!")
            return redirect("members")
    else:
        form = MemberForm(instance=member)
    return render(request, "library/add_member.html", {"form": form, "editing": True, "member": member})


@login_required
def delete_member_view(request, pk):
    member = get_object_or_404(Member, pk=pk)
    if request.method == "POST":
        member.delete()
        messages.success(request, "Member removed from the system.")
    return redirect("members")


# ---------------------------------------------------------------------------
# ISSUE / RETURN
# ---------------------------------------------------------------------------

@login_required
def issue_book_view(request):
    if request.method == "POST":
        form = IssueBookForm(request.POST)
        if form.is_valid():
            book = form.cleaned_data["book"]
            member = form.cleaned_data["member"]
            if book.available_copies < 1:
                messages.error(request, "This book has no available copies.")
                return redirect("issue_book")
            issue_date = timezone.localdate()
            due_date = issue_date + timezone.timedelta(days=14)
            CirculationRecord.objects.create(
                book=book, member=member, issue_date=issue_date, due_date=due_date, status="Issued"
            )
            book.available_copies -= 1
            book.save()
            messages.success(request, f'"{book.title}" issued to {member.name}. Due back on {due_date}.')
            return redirect("issue_book")
    else:
        form = IssueBookForm()
    active_issues = CirculationRecord.objects.filter(status="Issued").select_related("book", "member")
    return render(request, "library/issue_book.html", {"form": form, "active_issues": active_issues})


@login_required
def return_book_view(request):
    active_issues = CirculationRecord.objects.filter(status="Issued").select_related("book", "member")
    return render(request, "library/return_book.html", {"active_issues": active_issues})


@login_required
def process_return_view(request, pk):
    record = get_object_or_404(CirculationRecord, pk=pk, status="Issued")
    if request.method == "POST":
        today = timezone.localdate()
        record.return_date = today
        record.fine = record.calculate_fine(today)
        record.status = "Returned"
        record.save()

        book = record.book
        book.available_copies += 1
        book.save()

        if record.fine > 0:
            messages.success(request, f'Book returned. Late fine of Rs.{record.fine} applies.')
        else:
            messages.success(request, "Book returned on time. No fine charged.")
    return redirect("return_book")


# ---------------------------------------------------------------------------
# CIRCULATION HISTORY
# ---------------------------------------------------------------------------

@login_required
def circulation_history_view(request):
    records = CirculationRecord.objects.select_related("book", "member").all()
    return render(request, "library/circulation_history.html", {"records": records})


# ---------------------------------------------------------------------------
# REPORTS
# ---------------------------------------------------------------------------

@login_required
def reports_view(request):
    today = timezone.localdate()

    total_books = Book.objects.count()
    total_members = Member.objects.count()
    issued_today = CirculationRecord.objects.filter(issue_date=today).count()
    returned_today = CirculationRecord.objects.filter(return_date=today).count()
    overdue_books = CirculationRecord.objects.filter(status="Issued", due_date__lt=today).count()

    # Bar chart: books by genre
    genre_counts = Book.objects.values("genre").annotate(total=Count("id")).order_by("-total")
    genre_labels = [g["genre"] for g in genre_counts]
    genre_data = [g["total"] for g in genre_counts]

    # Pie chart: issued vs returned
    issued_total = CirculationRecord.objects.filter(status="Issued").count()
    returned_total = CirculationRecord.objects.filter(status="Returned").count()

    # Line chart: monthly circulation (last 6 months)
    months = []
    monthly_counts = []
    for i in range(5, -1, -1):
        month_date = (today.replace(day=1) - timezone.timedelta(days=30 * i))
        label = month_date.strftime("%b %Y")
        count = CirculationRecord.objects.filter(
            issue_date__year=month_date.year, issue_date__month=month_date.month
        ).count()
        months.append(label)
        monthly_counts.append(count)

    context = {
        "total_books": total_books,
        "total_members": total_members,
        "issued_today": issued_today,
        "returned_today": returned_today,
        "overdue_books": overdue_books,
        "genre_labels": json.dumps(genre_labels),
        "genre_data": json.dumps(genre_data),
        "issued_total": issued_total,
        "returned_total": returned_total,
        "months": json.dumps(months),
        "monthly_counts": json.dumps(monthly_counts),
    }
    return render(request, "library/reports.html", context)


# ---------------------------------------------------------------------------
# QR CODE
# ---------------------------------------------------------------------------

@login_required
def book_qr_view(request, pk):
    book = get_object_or_404(Book, pk=pk)
    url = request.build_absolute_uri(book.get_absolute_url())
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return HttpResponse(buf.getvalue(), content_type='image/png')


# ---------------------------------------------------------------------------
# FAVOURITES
# ---------------------------------------------------------------------------

@login_required
def toggle_favourite_view(request, pk):
    book = get_object_or_404(Book, pk=pk)
    fav, created = Favourite.objects.get_or_create(user=request.user, book=book)
    if not created:
        fav.delete()
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "books"
    return redirect(next_url)


@login_required
def favourites_view(request):
    favs = Favourite.objects.filter(user=request.user).select_related("book", "book__author")
    return render(request, "library/favourites.html", {"favs": favs})


# ---------------------------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------------------------

@login_required
def settings_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        request.user.first_name = request.POST.get("first_name", request.user.first_name)
        request.user.email = request.POST.get("email", request.user.email)
        profile.phone_number = request.POST.get("phone_number", profile.phone_number)
        request.user.save()
        profile.save()
        messages.success(request, "Settings updated successfully!")
        return redirect("settings")
    return render(request, "library/settings.html", {"profile": profile})
