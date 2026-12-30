import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class State:
    def __init__(self):
        self.quantity = 10
        self.requests = {}
        self.lock = threading.Lock()

class Handler(BaseHTTPRequestHandler):
    state = None

    def log_message(self, *_):
        pass

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/stock/SKU-001":
            with self.state.lock:
                return self.reply(200, {"sku":"SKU-001","available":self.state.quantity})
        return self.reply(404, {"code":"SKU_NOT_FOUND"})

    def do_POST(self):
        if self.path != "/reservations":
            return self.reply(404, {"code":"NOT_FOUND"})
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {"code":"UNSUPPORTED_MEDIA_TYPE"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 10000:
                return self.reply(400, {"code":"INVALID_JSON"})
            payload = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeDecodeError):
            return self.reply(400, {"code":"INVALID_JSON"})
        if not isinstance(payload, dict) or set(payload) != {"sku","quantity"}:
            return self.reply(422, {"code":"INVALID_PAYLOAD"})
        sku, qty = payload["sku"], payload["quantity"]
        if sku != "SKU-001":
            return self.reply(404, {"code":"SKU_NOT_FOUND"})
        if type(qty) is not int or qty <= 0:
            return self.reply(422, {"code":"INVALID_QUANTITY"})
        key = self.headers.get("Idempotency-Key")
        if not key or len(key) > 128:
            return self.reply(400, {"code":"INVALID_IDEMPOTENCY_KEY"})
        with self.state.lock:
            previous = self.state.requests.get(key)
            if previous:
                previous_payload, previous_result = previous
                if previous_payload != payload:
                    return self.reply(409, {"code":"IDEMPOTENCY_CONFLICT"})
                return self.reply(200, previous_result)
            if qty > self.state.quantity:
                return self.reply(409, {"code":"INSUFFICIENT_STOCK"})
            self.state.quantity -= qty
            result = {"reservationId": str(uuid.uuid4()), "sku":sku, "quantity":qty, "remaining":self.state.quantity}
            self.state.requests[key] = (payload, result)
            return self.reply(201, result)

def start_server(port=0):
    state = State()
    class IsolatedHandler(Handler):
        pass
    IsolatedHandler.state = state
    server = ThreadingHTTPServer(("127.0.0.1", port), IsolatedHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server

if __name__ == "__main__":
    server = start_server(8001)
    print("API em http://127.0.0.1:8001")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.shutdown()
