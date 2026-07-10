from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Author, Book, CirculationRecord, Member


class SignUpForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, label="Full Name")
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=20, required=True, label="Phone Number")

    class Meta:
        model = User
        fields = ["full_name", "username", "email", "phone_number", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        full_name = self.cleaned_data["full_name"].strip()
        parts = full_name.split(" ", 1)
        user.first_name = parts[0]
        user.last_name = parts[1] if len(parts) > 1 else ""
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class BookForm(forms.ModelForm):
    author_name = forms.CharField(max_length=200, label="Author")
    author_biography = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False, label="Author Biography")

    class Meta:
        model = Book
        fields = ["title", "isbn", "genre", "total_copies", "available_copies", "cover_image_url"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Book Title"}),
            "isbn": forms.TextInput(attrs={"class": "form-control", "placeholder": "ISBN"}),
            "genre": forms.Select(attrs={"class": "form-select"}),
            "total_copies": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "available_copies": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "cover_image_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["author_name"].widget.attrs.update({"class": "form-control", "placeholder": "Author Name"})
        self.fields["author_biography"].widget.attrs.update({"class": "form-control", "placeholder": "Short biography of the author"})
        if self.instance and self.instance.pk and self.instance.author_id:
            self.fields["author_name"].initial = self.instance.author.name
            self.fields["author_biography"].initial = self.instance.author.biography

    def clean(self):
        cleaned_data = super().clean()
        total = cleaned_data.get("total_copies")
        available = cleaned_data.get("available_copies")
        if total is not None and total < 0:
            self.add_error("total_copies", "Copies cannot be negative.")
        if available is not None and available < 0:
            self.add_error("available_copies", "Copies cannot be negative.")
        if total is not None and available is not None and available > total:
            self.add_error("available_copies", "Available copies cannot exceed total copies.")
        return cleaned_data

    def save(self, commit=True):
        book = super().save(commit=False)
        author, _ = Author.objects.get_or_create(name=self.cleaned_data["author_name"].strip())
        if self.cleaned_data.get("author_biography"):
            author.biography = self.cleaned_data["author_biography"]
            author.save()
        book.author = author
        if commit:
            book.save()
        return book


class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ["member_id", "name", "email", "phone_number"]
        widgets = {
            "member_id": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. MEM1001"}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Member Name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "member@example.com"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Phone Number"}),
        }


class IssueBookForm(forms.Form):
    member = forms.ModelChoiceField(queryset=Member.objects.all(), widget=forms.Select(attrs={"class": "form-select"}))
    book = forms.ModelChoiceField(queryset=Book.objects.filter(available_copies__gt=0), widget=forms.Select(attrs={"class": "form-select"}))
