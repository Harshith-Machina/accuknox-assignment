"""
One post_save receiver on Order that records evidence for all three
questions. Each management command sets `DEMO_STATE["mode"]` so the
receiver only does the work that question needs.
"""
import threading
import time

from django.db import connection
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import AuditLog, Order

# Shared, in-process scratch space the receiver writes into so the caller
# can inspect it afterwards.
DEMO_STATE = {"mode": None}

RECEIVER_SLEEP_SECONDS = 3


@receiver(post_save, sender=Order)
def order_saved(sender, instance, created, **kwargs):
    mode = DEMO_STATE.get("mode")

    if mode == "q1":
        print(f"  [receiver] started   at t={time.perf_counter():.3f}")
        time.sleep(RECEIVER_SLEEP_SECONDS)
        print(f"  [receiver] finished  at t={time.perf_counter():.3f}")
        DEMO_STATE["receiver_finished_at"] = time.perf_counter()

    elif mode == "q2":
        DEMO_STATE["receiver_thread_id"] = threading.get_ident()
        DEMO_STATE["receiver_thread_name"] = threading.current_thread().name

    elif mode == "q3":
        DEMO_STATE["receiver_in_atomic_block"] = connection.in_atomic_block
        DEMO_STATE["receiver_connection_id"] = id(connection.connection)
        AuditLog.objects.create(message=f"Order '{instance.name}' saved")
        print("  [receiver] wrote an AuditLog row")
