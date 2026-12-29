"""In-memory inventory service used by the sample walkthrough."""


class Inventory:
    def __init__(self):
        self._items = {}

    def add(self, sku, quantity):
        if not sku or quantity <= 0:
            raise ValueError("sku and a positive quantity are required")
        self._items[sku] = self._items.get(sku, 0) + quantity
        return self._items[sku]

    def remove(self, sku, quantity):
        if quantity <= 0 or quantity > self._items.get(sku, 0):
            raise ValueError("insufficient stock")
        self._items[sku] -= quantity
        return self._items[sku]

    def count(self, sku):
        return self._items.get(sku, 0)


if __name__ == "__main__":
    inv = Inventory()
    inv.add("bolt", 5)
    inv.remove("bolt", 2)
    print(f"bolt: {inv.count('bolt')}")
