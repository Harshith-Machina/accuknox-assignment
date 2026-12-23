"""
Question 1: By default, are Django signals executed synchronously or
asynchronously?

Proof: the receiver sleeps for 3 seconds. If signals were asynchronous,
Order.objects.create() would return immediately. Instead the caller is
blocked for the full 3 seconds and only continues after the receiver has
finished.
"""
import time

from django.core.management.base import BaseCommand

from signals_demo.models import Order
from signals_demo.signals import DEMO_STATE, RECEIVER_SLEEP_SECONDS


class Command(BaseCommand):
    help = "Q1: prove Django signals run synchronously"

    def handle(self, *args, **options):
        DEMO_STATE.clear()
        DEMO_STATE["mode"] = "q1"

        print(f"[caller]   calling save() at t={time.perf_counter():.3f}")
        start = time.perf_counter()
        Order.objects.create(name="q1-order")
        returned_at = time.perf_counter()
        elapsed = returned_at - start
        print(f"[caller]   save() returned at t={returned_at:.3f}")
        print(f"[caller]   save() took {elapsed:.2f}s "
              f"(receiver sleeps {RECEIVER_SLEEP_SECONDS}s)")

        receiver_done_first = DEMO_STATE["receiver_finished_at"] <= returned_at
        print(f"Receiver finished before save() returned: {receiver_done_first}")

        if elapsed >= RECEIVER_SLEEP_SECONDS and receiver_done_first:
            self.stdout.write(self.style.SUCCESS(
                "Answer: SYNCHRONOUS. The caller was blocked until the "
                "receiver finished."
            ))
        else:
            self.stdout.write(self.style.ERROR("Answer: asynchronous"))

        DEMO_STATE["mode"] = None
