# AccuKnox Django Trainee Assignment

A Django project with runnable proof for each question.

- `signals_demo/` app: Django Signals, Questions 1 to 3
- `rectangle/` app: Custom Classes in Python (the `Rectangle` class)

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
```

Each question has its own management command. `python manage.py test` runs the same checks as automated tests.

---

## Topic: Django Signals

All three demos use one `post_save` receiver on the `Order` model (`signals_demo/signals.py`).

### Question 1: Are Django signals executed synchronously or asynchronously by default?

**Answer: Synchronously.** `Signal.send()` loops through the connected receivers and calls each one directly, so the code that triggered the signal (here `save()`) does not continue until every receiver has returned.

**Proof** (`signals_demo/management/commands/q1_sync.py`): the receiver sleeps for 3 seconds. If signals were asynchronous, `save()` would return almost immediately. Instead it takes the full 3 seconds, and the receiver finishes before `save()` returns.

```bash
python manage.py q1_sync
```

```
[caller]   calling save() at t=239.803
  [receiver] started   at t=239.810
  [receiver] finished  at t=242.810
[caller]   save() returned at t=242.810
[caller]   save() took 3.01s (receiver sleeps 3s)
Receiver finished before save() returned: True
Answer: SYNCHRONOUS. The caller was blocked until the receiver finished.
```

### Question 2: Do Django signals run in the same thread as the caller?

**Answer: Yes.** Because receivers are plain function calls made from `send()`, they run in whichever thread called `send()`. Django does not start a new thread for them.

**Proof** (`signals_demo/management/commands/q2_thread.py`): the caller and the receiver each record `threading.get_ident()`. The ids match.

```bash
python manage.py q2_thread
```

```
[caller]   thread id = 139741509801408 (MainThread)
[receiver] thread id = 139741509801408 (MainThread)
Same thread: True
Answer: YES, the receiver runs in the same thread as the caller.
```

### Question 3: By default, do Django signals run in the same database transaction as the caller?

**Answer: Yes.** The receiver runs in the same thread, so it uses the same database connection, and therefore it is part of whatever transaction the caller has open. If the caller's transaction is rolled back, anything the receiver wrote is rolled back too. (If the caller has no open transaction, both simply run in Django's default autocommit mode.)

**Proof** (`signals_demo/management/commands/q3_transaction.py`): inside `transaction.atomic()` the caller saves an `Order`, and the receiver creates an `AuditLog` row. The caller then raises an exception to roll back. If the receiver had its own transaction, its `AuditLog` row would survive. It does not: both tables end up empty.

```bash
python manage.py q3_transaction
```

```
  [receiver] wrote an AuditLog row
  Inside the transaction: Orders=1, AuditLogs=1
[caller]   raising an error to roll the transaction back
Receiver saw an open transaction (in_atomic_block): True
Caller and receiver used the same DB connection: True
After rollback: Orders=0, AuditLogs=0
Answer: YES, the receiver's write was rolled back with the caller's, so it ran in the same transaction.
```

---

## Topic: Custom Classes in Python

Requirements:

1. An instance of `Rectangle` requires `length: int` and `width: int` to be initialized.
2. We can iterate over an instance of `Rectangle`.
3. Iterating gives the length first as `{'length': <VALUE_OF_LENGTH>}`, then the width as `{'width': <VALUE_OF_WIDTH>}`.

**Solution** (`rectangle/shapes.py`):

```python
class Rectangle:
    def __init__(self, length: int, width: int):
        for name, value in (("length", length), ("width", width)):
            # bool is a subclass of int, so reject it explicitly
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{name} must be an int, got {type(value).__name__}")
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
```

`__iter__` is a generator, so every `for` loop gets a fresh iterator and the rectangle can be iterated any number of times.

```bash
python manage.py rectangle_demo          # defaults: length=10, width=5
python manage.py rectangle_demo 7 3
```

```
Rectangle(length=10, width=5)
{'length': 10}
{'width': 5}
As a list: [{'length': 10}, {'width': 5}]
```

---

## Tests

```bash
python manage.py test
```

```
Ran 7 tests in 1.032s

OK
```
