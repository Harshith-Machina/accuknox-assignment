import threading
import time
from unittest import mock

from django.db import transaction
from django.test import TransactionTestCase

from . import signals
from .models import AuditLog, Order


class SignalTests(TransactionTestCase):
    def setUp(self):
        signals.DEMO_STATE.clear()

    def tearDown(self):
        signals.DEMO_STATE.clear()

    def test_q1_signals_are_synchronous(self):
        signals.DEMO_STATE["mode"] = "q1"
        with mock.patch.object(signals, "RECEIVER_SLEEP_SECONDS", 1):
            start = time.perf_counter()
            Order.objects.create(name="x")
            returned_at = time.perf_counter()
        self.assertGreaterEqual(returned_at - start, 1)
        self.assertLessEqual(signals.DEMO_STATE["receiver_finished_at"], returned_at)

    def test_q2_signals_run_in_callers_thread(self):
        signals.DEMO_STATE["mode"] = "q2"
        Order.objects.create(name="x")
        self.assertEqual(signals.DEMO_STATE["receiver_thread_id"], threading.get_ident())

    def test_q3_signals_share_callers_transaction(self):
        signals.DEMO_STATE["mode"] = "q3"
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                Order.objects.create(name="x")
                self.assertEqual(AuditLog.objects.count(), 1)
                raise RuntimeError("rollback")
        self.assertTrue(signals.DEMO_STATE["receiver_in_atomic_block"])
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(AuditLog.objects.count(), 0)
