"""Migration 0003 must apply on a database that already holds rows breaking its new rules."""
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class Migration0003CleanupTests(TransactionTestCase):
    before = [("inventory", "0002_stockmovement")]
    after = [("inventory", "0003_hardening_constraints")]

    def setUp(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.before)
        apps = executor.loader.project_state(self.before).apps
        User = apps.get_model("accounts", "User")
        Category = apps.get_model("inventory", "Category")
        Product = apps.get_model("inventory", "Product")
        StockMovement = apps.get_model("inventory", "StockMovement")
        owner = User.objects.create(email="o@example.com", full_name="Owner", role="OWNER", password="x")
        self.first = Category.objects.create(name="Canned goods", created_by=owner)
        second = Category.objects.create(name="canned goods", created_by=owner)
        product = Product.objects.create(category=second, product_code="sard-1", name="Sardinas", unit="can",
                                         cost_price=1, selling_price=2, created_by=owner, stock_qty=5)
        StockMovement.objects.create(product=product, recorded_by=owner, movement_type="ADJUSTMENT",
                                     quantity_change=-1, reason="")
        self.product_pk = product.pk

    def tearDown(self):
        MigrationExecutor(connection).migrate(MigrationExecutor(connection).loader.graph.leaf_nodes())

    def test_migration_cleans_rows_then_adds_constraints(self):
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(self.after)
        apps = executor.loader.project_state(self.after).apps
        Category = apps.get_model("inventory", "Category")
        Product = apps.get_model("inventory", "Product")
        StockMovement = apps.get_model("inventory", "StockMovement")
        self.assertEqual(list(Category.objects.values_list("name", flat=True)), ["Canned goods"])
        product = Product.objects.get(pk=self.product_pk)
        self.assertEqual((product.category_id, product.product_code), (self.first.pk, "SARD-1"))
        self.assertEqual(StockMovement.objects.get().reason, "Reason not recorded")
