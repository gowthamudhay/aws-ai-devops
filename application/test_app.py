import io
import json
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from app import application


class ShopTests(unittest.TestCase):
    def call_api(self, path, currency="GBP"):
        log = io.StringIO()
        with patch.dict(os.environ, SHOP_CURRENCY=currency), redirect_stdout(log):
            result = []
            data = application({"PATH_INFO": path}, lambda status, headers: result.append(status))
        event = json.loads(log.getvalue())
        self.assertEqual(event["status"], int(result[0][:3]))
        return json.loads(data[0]), event

    def test_prices(self):
        body, event = self.call_api("/products")
        self.assertEqual(event["status"], 200)
        self.assertEqual(body["products"][0]["currency"], "GBP")

    def test_incident(self):
        body, event = self.call_api("/products", " ")
        self.assertEqual(event["status"], 500)
        self.assertEqual(event["level"], "ERROR")
        self.assertIn("SHOP_CURRENCY", event["detail"])
        self.assertNotIn("SHOP_CURRENCY", str(body))
        self.assertEqual(body["request_id"], event["request_id"])

    def test_health_during_incident(self):
        self.assertEqual(self.call_api("/health", " ")[1]["status"], 200)

    def test_unknown(self):
        self.assertEqual(self.call_api("/missing")[1]["status"], 404)
