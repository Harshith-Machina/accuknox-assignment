"""
Question 2: Do Django signals run in the same thread as the caller?

Proof: record threading.get_ident() in the caller and inside the receiver,
then compare them.
"""
import threading

from django.core.management.base import BaseCommand

from signals_demo.models import Order
from signals_demo.signals import DEMO_STATE


class Command(BaseCommand):
    help = "Q2: prove Django signals run in the caller's thread"

    def handle(self, *args, **options):
        DEMO_STATE.clear()
        DEMO_STATE["mode"] = "q2"

        caller_id = threading.get_ident()
        caller_name = threading.current_thread().name
        Order.objects.create(name="q2-order")

        receiver_id = DEMO_STATE["receiver_thread_id"]
        receiver_name = DEMO_STATE["receiver_thread_name"]

        print(f"[caller]   thread id = {caller_id} ({caller_name})")
        print(f"[receiver] thread id = {receiver_id} ({receiver_name})")
        print(f"Same thread: {caller_id == receiver_id}")

        if caller_id == receiver_id:
            self.stdout.write(self.style.SUCCESS(
                "Answer: YES, the receiver runs in the same thread as the caller."
            ))
        else:
            self.stdout.write(self.style.ERROR("Answer: different threads"))

        DEMO_STATE["mode"] = None
