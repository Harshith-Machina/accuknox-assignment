from django.core.management.base import BaseCommand

from rectangle.shapes import Rectangle


class Command(BaseCommand):
    help = "Custom Classes: iterate over a Rectangle"

    def add_arguments(self, parser):
        parser.add_argument("length", type=int, nargs="?", default=10)
        parser.add_argument("width", type=int, nargs="?", default=5)

    def handle(self, *args, **options):
        rect = Rectangle(options["length"], options["width"])
        print(repr(rect))
        for item in rect:
            print(item)
        print("As a list:", list(rect))
