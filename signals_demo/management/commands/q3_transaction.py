"""
Question 3: By default, do Django signals run in the same database
transaction as the caller?

Proof: the caller opens transaction.atomic(), saves an Order (the receiver
writes an AuditLog row), then raises an exception to roll back. If the
receiver ran in its own transaction, its AuditLog row would survive the
rollback. It does not: both rows disappear together.
"""
from django.core.management.base import BaseCommand
from django.db import connection, transaction

from signals_demo.models import AuditLog, Order
from signals_demo.signals import DEMO_STATE


class Command(BaseCommand):
    help = "Q3: prove Django signals run in the caller's DB transaction"

    def handle(self, *args, **options):
        Order.objects.all().delete()
        AuditLog.objects.all().delete()
        DEMO_STATE.clear()
        DEMO_STATE["mode"] = "q3"

        try:
            with transaction.atomic():
                caller_connection_id = id(connection.connection)
                Order.objects.create(name="q3-order")
                print(f"  Inside the transaction: Orders={Order.objects.count()}, "
                      f"AuditLogs={AuditLog.objects.count()}")
                print("[caller]   raising an error to roll the transaction back")
                raise RuntimeError("force rollback")
        except RuntimeError:
            pass

        orders = Order.objects.count()
        logs = AuditLog.objects.count()
        print(f"Receiver saw an open transaction (in_atomic_block): "
              f"{DEMO_STATE['receiver_in_atomic_block']}")
        print(f"Caller and receiver used the same DB connection: "
              f"{caller_connection_id == DEMO_STATE['receiver_connection_id']}")
        print(f"After rollback: Orders={orders}, AuditLogs={logs}")

        if orders == 0 and logs == 0:
            self.stdout.write(self.style.SUCCESS(
                "Answer: YES, the receiver's write was rolled back with the "
                "caller's, so it ran in the same transaction."
            ))
        else:
            self.stdout.write(self.style.ERROR(
                "Answer: NO, the receiver's write survived the rollback."
            ))

        DEMO_STATE["mode"] = None
