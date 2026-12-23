from django.test import SimpleTestCase

from .shapes import Rectangle


class RectangleTests(SimpleTestCase):
    def test_iteration_order_and_format(self):
        self.assertEqual(list(Rectangle(10, 5)), [{"length": 10}, {"width": 5}])

    def test_can_iterate_more_than_once(self):
        rect = Rectangle(3, 4)
        self.assertEqual(list(rect), list(rect))

    def test_requires_both_arguments(self):
        with self.assertRaises(TypeError):
            Rectangle(10)

    def test_rejects_non_int(self):
        for bad in (2.5, "3", None, True):
            with self.assertRaises(TypeError):
                Rectangle(bad, 5)
            with self.assertRaises(TypeError):
                Rectangle(5, bad)
