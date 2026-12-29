import unittest

from inventory import Inventory


class InventoryTest(unittest.TestCase):
    def test_add_and_remove(self):
        inv = Inventory()
        inv.add("bolt", 5)
        self.assertEqual(inv.remove("bolt", 2), 3)

    def test_rejects_overdraw(self):
        with self.assertRaises(ValueError):
            Inventory().remove("bolt", 1)

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            Inventory().add("", 1)
