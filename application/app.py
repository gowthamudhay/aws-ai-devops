"""Local shop API. Run with Python 3.10+."""
import json
import os
from datetime import datetime, timezone
from uuid import uuid4
from wsgiref.simple_server import make_server


def application(environ, start_response):
    path = environ["PATH_INFO"]
    request_id = uuid4().hex
    status = "200 OK"
    detail = None
    if path == "/":
        body = {"service": "shop", "routes": ["/health", "/products"]}
    elif path == "/health":
        body = {"status": "ok"}
    elif path == "/products":
        currency = os.getenv("SHOP_CURRENCY", "GBP").strip()
        if currency:
            body = {"products": [{"name": "Coffee", "price": 3, "currency": currency}]}
        else:
            status = "500 Internal Server Error"
            detail = "SHOP_CURRENCY is blank. Cannot format product prices."
            body = {"error": "Products unavailable", "request_id": request_id}
    else:
        status = "404 Not Found"
        body = {"error": "Unknown route"}

    event = dict(timestamp=datetime.now(timezone.utc).isoformat(), service="shop",
                 request_id=request_id, route=path if path in ("/", "/health", "/products") else "unknown",
                 status=int(status[:3]), level="ERROR" if detail else "INFO")
    if detail:
        event["detail"] = detail
    print(json.dumps(event), flush=True)
    data = json.dumps(body).encode()
    start_response(status, [("Content-Type", "application/json"),
                            ("Content-Length", str(len(data))), ("X-Request-ID", request_id)])
    return [data]


if __name__ == "__main__":
    with make_server("127.0.0.1", 8000, application) as server:
        print("Open http://127.0.0.1:8000/products", flush=True)
        server.serve_forever()
