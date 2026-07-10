from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    # Auth
    path("", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("signup/", views.signup_view, name="signup"),
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(template_name="registration/password_reset.html"),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(template_name="registration/password_reset_done.html"),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(template_name="registration/password_reset_confirm.html"),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(template_name="registration/password_reset_complete.html"),
        name="password_reset_complete",
    ),

    # Dashboard
    path("home/", views.home_view, name="home"),

    # Books
    path("books/", views.book_list_view, name="books"),
    path("books/add/", views.add_book_view, name="add_book"),
    path("books/<int:pk>/", views.book_detail_view, name="book_detail"),
    path("books/<int:pk>/edit/", views.edit_book_view, name="edit_book"),
    path("books/<int:pk>/delete/", views.delete_book_view, name="delete_book"),
    path("books/<int:pk>/favourite/", views.toggle_favourite_view, name="toggle_favourite"),
    path("books/<int:pk>/qr/", views.book_qr_view, name="book_qr"),
    path("favourites/", views.favourites_view, name="favourites"),

    # Members
    path("members/", views.member_list_view, name="members"),
    path("members/add/", views.add_member_view, name="add_member"),
    path("members/<int:pk>/edit/", views.edit_member_view, name="edit_member"),
    path("members/<int:pk>/delete/", views.delete_member_view, name="delete_member"),

    # Issue / Return
    path("issue/", views.issue_book_view, name="issue_book"),
    path("return/", views.return_book_view, name="return_book"),
    path("return/<int:pk>/", views.process_return_view, name="process_return"),

    # History & Reports
    path("circulation-history/", views.circulation_history_view, name="circulation_history"),
    path("reports/", views.reports_view, name="reports"),
    path("settings/", views.settings_view, name="settings"),
]
