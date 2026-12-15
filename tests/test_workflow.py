from dataclasses import FrozenInstanceError
from decimal import Decimal as D
import unittest
from app.catalog import Selection, load_demo_catalog
from app.pricing import PricingError
from app.workflow import Actor, QuoteWorkflow, Role, Status, WorkflowError

ENGINEER = Actor("engineer-demo", Role.ENGINEER)
ADMIN = Actor("admin-demo", Role.ADMINISTRATION)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.catalog = load_demo_catalog()
        self.workflow = QuoteWorkflow(self.catalog)

    def create(self, customer="DEMO-001", code="SCF-001"):
        return self.workflow.create(ENGINEER, customer, "Synthetic Project", "Demo Site",
                                    (Selection(code, D("1")),))

    def approved(self):
        q = self.create()
        self.workflow.submit(ADMIN, q.quote_id, q.revision)
        return self.workflow.approve(ENGINEER, q.quote_id, q.revision)

    def test_synthetic_catalog_has_fifteen_services_and_five_customers(self):
        self.assertEqual(len(self.catalog.services), 15)
        self.assertEqual(len(self.catalog.customers), 5)
        self.assertEqual({s.group for s in self.catalog.services},
                         {"scaffolding", "safety", "consultation"})

    def test_customer_group_rates_and_exact_prices(self):
        q = self.create()
        self.assertEqual(q.lines[0].discount, D("3"))
        self.assertEqual(q.lines[0].service.base_price, D("1000"))
        self.assertEqual(q.totals().total, D("1144.60"))

    def test_engineer_only_creation(self):
        with self.assertRaises(PermissionError):
            self.workflow.create(ADMIN, "DEMO-001", "P", "L", (Selection("SCF-001", D("1")),))

    def test_unknown_and_duplicate_service_rejected(self):
        for selections in [(Selection("UNKNOWN", D("1")),),
                           (Selection("SCF-001", D("1")), Selection("SCF-001", D("2")))]:
            with self.subTest(selections=selections), self.assertRaises(PricingError):
                self.catalog.resolve("DEMO-001", selections)

    def test_fractional_plan_rejected_but_hour_allowed(self):
        with self.assertRaises(PricingError):
            self.catalog.resolve("DEMO-001", (Selection("SCF-001", D("1.5")),))
        self.assertEqual(self.catalog.resolve("DEMO-001",
            (Selection("CON-001", D("1.5")),))[0].quantity, D("1.5"))

    def test_missing_discount_blocks_submit_until_explicit_zero(self):
        q = self.create("DEMO-005", "SAF-001")
        self.assertIsNone(q.lines[0].discount)
        with self.assertRaises(WorkflowError):
            self.workflow.submit(ADMIN, q.quote_id, 1)
        q = self.workflow.set_discount(ADMIN, q.quote_id, 1, "safety", D("0"), "Explicit no-discount")
        self.assertIsNone(self.catalog.customer("DEMO-005").discount_for("safety"))
        self.assertEqual(self.workflow.submit(ADMIN, q.quote_id, q.revision).status, Status.PENDING)

    def test_override_requires_reason_and_preserves_original(self):
        q = self.create()
        with self.assertRaises(WorkflowError):
            self.workflow.set_discount(ADMIN, q.quote_id, 1, "scaffolding", D("10"), " ")
        q2 = self.workflow.set_discount(ADMIN, q.quote_id, 1, "scaffolding", D("10"), "One-off")
        self.assertEqual((q2.lines[0].original_discount, q2.lines[0].discount), (D("3"), D("10")))
        self.assertEqual(self.workflow.get(q.quote_id, 1).lines[0].discount, D("3"))
        self.assertEqual(self.workflow.audit[-1].previous, ("3",))
        self.assertEqual(self.workflow.audit[-1].actor_id, ADMIN.user_id)
        self.assertEqual(self.catalog.customer("DEMO-001").discount_for("scaffolding"), D("3"))

    def test_explicit_profile_save_does_not_change_other_quotes(self):
        old = self.create()
        self.workflow.set_discount(ADMIN, old.quote_id, 1, "scaffolding", D("12"),
                                   "New agreement", save_to_profile=True)
        self.assertEqual(self.create().lines[0].discount, D("12"))
        self.assertEqual(old.lines[0].discount, D("3"))
        self.assertTrue(self.workflow.audit[-2].saved_to_profile)

    def test_only_engineer_can_approve_and_only_admin_can_submit(self):
        q = self.create()
        with self.assertRaises(PermissionError):
            self.workflow.submit(ENGINEER, q.quote_id, 1)
        self.workflow.submit(ADMIN, q.quote_id, 1)
        with self.assertRaises(PermissionError):
            self.workflow.approve(ADMIN, q.quote_id, 1)
        self.assertEqual(self.workflow.approve(ENGINEER, q.quote_id, 1).approved_by, ENGINEER.user_id)

    def test_cannot_approve_unsubmitted_or_edit_pending(self):
        q = self.create()
        with self.assertRaises(WorkflowError):
            self.workflow.approve(ENGINEER, q.quote_id, 1)
        self.workflow.submit(ADMIN, q.quote_id, 1)
        with self.assertRaises(WorkflowError):
            self.workflow.set_discount(ADMIN, q.quote_id, 1, "scaffolding", D("5"), "Change")

    def test_return_for_changes_then_resubmit(self):
        q = self.create()
        self.workflow.submit(ADMIN, q.quote_id, 1)
        self.workflow.request_changes(ENGINEER, q.quote_id, 1, "Review discount")
        q = self.workflow.set_discount(ADMIN, q.quote_id, 1, "scaffolding", D("5"), "Adjusted")
        self.workflow.submit(ADMIN, q.quote_id, q.revision)
        self.assertEqual(self.workflow.approve(ENGINEER, q.quote_id, q.revision).status, Status.APPROVED)

    def test_revision_invalidates_export_and_old_approval_cannot_be_reused(self):
        q = self.approved()
        self.assertEqual(self.workflow.require_exportable(ADMIN, q.quote_id, 1), q)
        revised = self.workflow.revise(ADMIN, q.quote_id, 1, "Customer requested revision")
        self.assertIsNone(revised.approved_by)
        self.assertEqual(self.workflow.get(q.quote_id, 1).status, Status.APPROVED)
        for revision in (1, revised.revision):
            with self.subTest(revision=revision), self.assertRaises(WorkflowError):
                self.workflow.require_exportable(ADMIN, q.quote_id, revision)

    def test_snapshot_preserved_and_refresh_explicit(self):
        q = self.create()
        self.catalog.update_base_price("SCF-001", D("2000"), "demo-v2")
        self.catalog.save_discount("DEMO-001", "scaffolding", D("20"))
        self.assertEqual(q.totals().total, D("1144.60"))
        updated = self.workflow.refresh_prices(ADMIN, q.quote_id, 1, "Use new catalog")
        self.assertEqual(updated.lines[0].service.price_version, "demo-v2")
        self.assertEqual(updated.totals().total, D("1888.00"))

    def test_snapshot_cannot_be_mutated(self):
        q = self.create()
        with self.assertRaises(FrozenInstanceError):
            q.lines[0].service.base_price = D("1")

    def test_stale_revision_rejected(self):
        q = self.create()
        self.workflow.set_discount(ADMIN, q.quote_id, 1, "scaffolding", D("10"), "Adjusted")
        with self.assertRaises(WorkflowError):
            self.workflow.submit(ADMIN, q.quote_id, 1)

    def test_incomplete_project_blocks_submission(self):
        q = self.workflow.create(ENGINEER, "DEMO-001", "", "", (Selection("SCF-001", D("1")),))
        with self.assertRaises(WorkflowError):
            self.workflow.submit(ADMIN, q.quote_id, 1)

    def test_invalid_discount_or_absent_group_leaves_revision_unchanged(self):
        q = self.create()
        for group, discount in [("scaffolding", D("101")), ("safety", D("10"))]:
            with self.subTest(group=group), self.assertRaises((PricingError, WorkflowError)):
                self.workflow.set_discount(ADMIN, q.quote_id, 1, group, discount, "Invalid")
        self.assertEqual(self.workflow.get(q.quote_id).revision, 1)
