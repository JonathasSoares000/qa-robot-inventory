from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
import requests
from app.api import start_server

class InventoryKeywords:
    ROBOT_LIBRARY_SCOPE = "TEST"

    def __init__(self):
        self.server = None
        self.base_url = None

    def start_mock_api(self):
        if self.server:
            self.stop_mock_api()
        self.server = start_server()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"

    def stop_mock_api(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    def reserve(self, quantity, sku="SKU-001", key=None):
        if key is None:
            key = str(uuid4())
        return requests.post(f"{self.base_url}/reservations", json={"sku":sku,"quantity":quantity}, headers={"Idempotency-Key":key}, timeout=3)

    def reserve_raw(self, body, content_type="application/json", key="invalid-json"):
        return requests.post(f"{self.base_url}/reservations", data=body, headers={"Idempotency-Key":key, "Content-Type":content_type}, timeout=3)

    def get_stock(self):
        response = requests.get(f"{self.base_url}/stock/SKU-001", timeout=3)
        response.raise_for_status()
        return response.json()["available"]

    def status_should_be(self, response, expected):
        assert response.status_code == int(expected), f"Esperado {expected}, obtido {response.status_code}: {response.text}"

    def error_should_be(self, response, code):
        assert response.json()["code"] == code

    def stock_should_be(self, expected):
        assert self.get_stock() == int(expected), f"Esperado {expected}, obtido {self.get_stock()}"

    def same_reservation_should_be_returned(self, first, second):
        assert first.json() == second.json()

    def different_ids_should_be_returned(self, first, second):
        assert first.json()["reservationId"] != second.json()["reservationId"]

    def concurrent_reservations_should_preserve_stock(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            future_a = pool.submit(self.reserve, 7)
            future_b = pool.submit(self.reserve, 7)
            statuses = sorted([future_a.result().status_code, future_b.result().status_code])
        assert statuses == [201, 409], statuses
        self.stock_should_be(3)
