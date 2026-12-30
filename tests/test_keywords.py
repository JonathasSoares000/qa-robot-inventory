import pytest
from libraries.InventoryKeywords import InventoryKeywords

@pytest.fixture
def inventory():
    kw = InventoryKeywords()
    kw.start_mock_api()
    yield kw
    kw.stop_mock_api()

def test_success(inventory):
    r = inventory.reserve(3)
    inventory.status_should_be(r, 201)
    inventory.stock_should_be(7)

def test_insufficient_stock(inventory):
    r = inventory.reserve(11)
    inventory.status_should_be(r, 409)
    inventory.error_should_be(r, "INSUFFICIENT_STOCK")
    inventory.stock_should_be(10)

def test_idempotency(inventory):
    first = inventory.reserve(3, key="key-1")
    second = inventory.reserve(3, key="key-1")
    inventory.status_should_be(first, 201)
    inventory.status_should_be(second, 200)
    inventory.same_reservation_should_be_returned(first, second)
    inventory.stock_should_be(7)

def test_idempotency_conflict(inventory):
    inventory.reserve(3, key="key-1")
    r = inventory.reserve(4, key="key-1")
    inventory.status_should_be(r, 409)
    inventory.error_should_be(r, "IDEMPOTENCY_CONFLICT")
    inventory.stock_should_be(7)

@pytest.mark.parametrize("bad", [0, -1, "2", True, None, 2.5])
def test_bad_quantity(inventory,bad):
    r = inventory.reserve(bad)
    inventory.status_should_be(r,422)

def test_nonexistent_sku(inventory):
    r = inventory.reserve(1,sku="SKU-999")
    inventory.status_should_be(r,404)

def test_invalid_json(inventory):
    r = inventory.reserve_raw("{broken")
    inventory.status_should_be(r,400)

def test_content_type(inventory):
    r = inventory.reserve_raw("abc",content_type="text/plain")
    inventory.status_should_be(r,415)

def test_concurrency(inventory):
    inventory.concurrent_reservations_should_preserve_stock()

def test_different_reservations(inventory):
    a,b=inventory.reserve(2),inventory.reserve(2)
    inventory.different_ids_should_be_returned(a,b)
    inventory.stock_should_be(6)
