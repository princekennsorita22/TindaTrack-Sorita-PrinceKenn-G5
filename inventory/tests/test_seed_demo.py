from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from accounts.models import User
from inventory.models import Category, Product


class SeedDemoTests(TestCase):
    def run_seed(self):
        call_command("seed_demo", stdout=StringIO())

    def test_creates_accounts_and_sample_data_and_can_run_twice(self):
        self.run_seed()
        self.run_seed()
        self.assertEqual(User.objects.filter(email__endswith="@tindatrack.test").count(), 2)
        self.assertEqual(Category.objects.count(), 3)
        self.assertEqual(Product.objects.count(), 6)

    def test_reuses_category_with_different_capitals(self):
        owner = User.objects.create_user(email="me@example.com", password="x-Long-Pass-1", full_name="Me", role="OWNER")
        existing = Category.objects.create(name="canned goods", created_by=owner)
        self.run_seed()
        self.assertEqual(Category.objects.filter(name__iexact="canned goods").count(), 1)
        self.assertEqual(Product.objects.get(product_code="SARD-155").category, existing)
