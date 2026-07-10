from django.contrib import admin
from django.utils.html import format_html

from .models import Author, Book, CirculationRecord, Member, Profile


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "genre", "isbn", "total_copies", "available_copies", "cover_preview"]
    list_filter = ["genre", "author"]
    search_fields = ["title", "isbn", "author__name"]
    list_per_page = 25

    def cover_preview(self, obj):
        if obj.cover_image_url:
            return format_html('<img src="{}" style="height:50px;border-radius:4px;" />', obj.cover_image_url)
        return "-"

    cover_preview.short_description = "Cover"


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ["member_id", "name", "email", "phone_number", "joined_date", "borrowed_books_count"]
    search_fields = ["member_id", "name", "email"]
    list_filter = ["joined_date"]
    list_per_page = 25


@admin.register(CirculationRecord)
class CirculationRecordAdmin(admin.ModelAdmin):
    list_display = ["book", "member", "issue_date", "due_date", "return_date", "fine", "status"]
    list_filter = ["status", "issue_date"]
    search_fields = ["book__title", "member__name"]
    list_per_page = 25


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "phone_number"]
    search_fields = ["user__username", "phone_number"]
