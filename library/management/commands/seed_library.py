import os
import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from library.models import Author, Book, CirculationRecord, Member

SAMPLE_BOOKS = [
    {"title": "The Silent Ocean", "author": "Elena Marsh", "bio": "Elena Marsh is an award-winning novelist known for atmospheric literary fiction set along coastlines.", "genre": "Fiction", "isbn": "9780000000001", "cover": "https://covers.openlibrary.org/b/id/8231856-L.jpg"},
    {"title": "Quantum Horizons", "author": "Dr. Rajiv Menon", "bio": "Dr. Rajiv Menon is a theoretical physicist and science communicator with over 20 years of research experience.", "genre": "Science", "isbn": "9780000000002", "cover": "https://covers.openlibrary.org/b/id/8235116-L.jpg"},
    {"title": "Code Beyond Borders", "author": "Sara Kim", "bio": "Sara Kim is a software engineer and author writing about the global tech industry.", "genre": "Technology", "isbn": "9780000000003", "cover": "https://covers.openlibrary.org/b/id/8236155-L.jpg"},
    {"title": "Empires of Dust", "author": "Thomas Whitfield", "bio": "Thomas Whitfield is a historian specializing in ancient civilizations and their downfall.", "genre": "History", "isbn": "9780000000004", "cover": "https://covers.openlibrary.org/b/id/8237133-L.jpg"},
    {"title": "The Cartographer's Daughter", "author": "Elena Marsh", "bio": "Elena Marsh is an award-winning novelist known for atmospheric literary fiction set along coastlines.", "genre": "Fiction", "isbn": "9780000000005", "cover": "https://covers.openlibrary.org/b/id/8238129-L.jpg"},
    {"title": "A Life in Letters", "author": "Margaret Ives", "bio": "Margaret Ives is a biographer celebrated for her deeply researched portraits of 20th century figures.", "genre": "Biography", "isbn": "9780000000006", "cover": "https://covers.openlibrary.org/b/id/8239088-L.jpg"},
    {"title": "The Last Enchanted Forest", "author": "Nia Torres", "bio": "Nia Torres writes sweeping fantasy epics inspired by folklore from around the world.", "genre": "Fantasy", "isbn": "9780000000007", "cover": "https://covers.openlibrary.org/b/id/8240013-L.jpg"},
    {"title": "Murder on Platform Nine", "author": "Charles Ashby", "bio": "Charles Ashby is a mystery writer whose detective novels are set in golden-age Britain.", "genre": "Mystery", "isbn": "9780000000008", "cover": "https://covers.openlibrary.org/b/id/8241010-L.jpg"},
    {"title": "Hearts Across the Valley", "author": "Priya Nair", "bio": "Priya Nair writes heartfelt contemporary romance novels exploring family and identity.", "genre": "Romance", "isbn": "9780000000009", "cover": "https://covers.openlibrary.org/b/id/8242017-L.jpg"},
    {"title": "Atomic Habits Reimagined", "author": "Marcus Bell", "bio": "Marcus Bell is a productivity coach and bestselling author of self-improvement guides.", "genre": "Self-Help", "isbn": "9780000000010", "cover": "https://covers.openlibrary.org/b/id/8243021-L.jpg"},
    {"title": "Whispers of the Wind", "author": "Yuki Tanaka", "bio": "Yuki Tanaka is a celebrated poet whose work blends nature imagery with quiet introspection.", "genre": "Poetry", "isbn": "9780000000011", "cover": "https://covers.openlibrary.org/b/id/8244033-L.jpg"},
    {"title": "The Brave Little Robot", "author": "Sam Okafor", "bio": "Sam Okafor writes imaginative picture books that introduce children to big ideas.", "genre": "Children", "isbn": "9780000000012", "cover": "https://covers.openlibrary.org/b/id/8245045-L.jpg"},
    {"title": "Neural Nights", "author": "Dr. Rajiv Menon", "bio": "Dr. Rajiv Menon is a theoretical physicist and science communicator with over 20 years of research experience.", "genre": "Science", "isbn": "9780000000013", "cover": "https://covers.openlibrary.org/b/id/8246050-L.jpg"},
    {"title": "Cloud Native Foundations", "author": "Sara Kim", "bio": "Sara Kim is a software engineer and author writing about the global tech industry.", "genre": "Technology", "isbn": "9780000000014", "cover": "https://covers.openlibrary.org/b/id/8247061-L.jpg"},
    {"title": "The Forgotten Dynasty", "author": "Thomas Whitfield", "bio": "Thomas Whitfield is a historian specializing in ancient civilizations and their downfall.", "genre": "History", "isbn": "9780000000015", "cover": "https://covers.openlibrary.org/b/id/8248072-L.jpg"},
    {"title": "Beneath a Borrowed Sky", "author": "Elena Marsh", "bio": "Elena Marsh is an award-winning novelist known for atmospheric literary fiction set along coastlines.", "genre": "Fiction", "isbn": "9780000000016", "cover": "https://covers.openlibrary.org/b/id/8249083-L.jpg"},
    {"title": "The Diplomat's Notebook", "author": "Margaret Ives", "bio": "Margaret Ives is a biographer celebrated for her deeply researched portraits of 20th century figures.", "genre": "Biography", "isbn": "9780000000017", "cover": "https://covers.openlibrary.org/b/id/8250094-L.jpg"},
    {"title": "Dragons of the Ember Coast", "author": "Nia Torres", "bio": "Nia Torres writes sweeping fantasy epics inspired by folklore from around the world.", "genre": "Fantasy", "isbn": "9780000000018", "cover": "https://covers.openlibrary.org/b/id/8251105-L.jpg"},
    {"title": "The Vanishing Witness", "author": "Charles Ashby", "bio": "Charles Ashby is a mystery writer whose detective novels are set in golden-age Britain.", "genre": "Mystery", "isbn": "9780000000019", "cover": "https://covers.openlibrary.org/b/id/8252116-L.jpg"},
    {"title": "Letters to My Younger Self", "author": "Marcus Bell", "bio": "Marcus Bell is a productivity coach and bestselling author of self-improvement guides.", "genre": "Self-Help", "isbn": "9780000000020", "cover": "https://covers.openlibrary.org/b/id/8253127-L.jpg"},
]

SAMPLE_MEMBERS = [
    {"member_id": "MEM1001", "name": "Aditi Sharma", "email": "aditi.sharma@example.com", "phone": "9810000001"},
    {"member_id": "MEM1002", "name": "Rohan Verma", "email": "rohan.verma@example.com", "phone": "9810000002"},
    {"member_id": "MEM1003", "name": "Ishaan Gupta", "email": "ishaan.gupta@example.com", "phone": "9810000003"},
    {"member_id": "MEM1004", "name": "Meera Iyer", "email": "meera.iyer@example.com", "phone": "9810000004"},
    {"member_id": "MEM1005", "name": "Kabir Singh", "email": "kabir.singh@example.com", "phone": "9810000005"},
]


class Command(BaseCommand):
    help = "Seeds the database with 20 sample books, sample members, and a default superuser."

    def handle(self, *args, **options):
        # Superuser
        admin_username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "admin")
        admin_password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "admin12345")
        admin_email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "admin@digitallibrary.com")
        if not User.objects.filter(username=admin_username).exists():
            User.objects.create_superuser(admin_username, admin_email, admin_password)
            self.stdout.write(self.style.SUCCESS(f"Superuser '{admin_username}' created."))
        else:
            self.stdout.write("Superuser already exists, skipping.")

        # Books + Authors
        created_books = 0
        for entry in SAMPLE_BOOKS:
            author, _ = Author.objects.get_or_create(name=entry["author"], defaults={"biography": entry["bio"]})
            if not author.biography:
                author.biography = entry["bio"]
                author.save()
            total = random.randint(2, 8)
            available = random.randint(0, total)
            _, created = Book.objects.get_or_create(
                isbn=entry["isbn"],
                defaults={
                    "title": entry["title"],
                    "author": author,
                    "genre": entry["genre"],
                    "total_copies": total,
                    "available_copies": available,
                    "cover_image_url": entry["cover"],
                },
            )
            if created:
                created_books += 1
        self.stdout.write(self.style.SUCCESS(f"{created_books} sample books created."))

        # Members
        created_members = 0
        for entry in SAMPLE_MEMBERS:
            _, created = Member.objects.get_or_create(
                member_id=entry["member_id"],
                defaults={"name": entry["name"], "email": entry["email"], "phone_number": entry["phone"]},
            )
            if created:
                created_members += 1
        self.stdout.write(self.style.SUCCESS(f"{created_members} sample members created."))

        self.stdout.write(self.style.SUCCESS("Library seeding complete."))
