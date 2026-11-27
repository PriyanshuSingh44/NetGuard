"""
test_app.py — Basic smoke tests for NetGuard.
"""

import unittest

from application.aggregator import app, engine
from application.edge_node import extract_features, generate_traffic_window


class TestNetGuard(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health_endpoint(self):
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["status"], "ok")
        self.assertIn("model", data)

    def test_dashboard_responds(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"html", resp.data.lower())

    def test_stats_endpoint(self):
        resp = self.client.get("/api/stats")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("total_windows", resp.get_json())

    def test_simulated_ingest(self):
        packets, _ = generate_traffic_window(20)
        features = extract_features(packets, "AP-01")
        result = engine.ingest(features, ground_truth="normal")
        self.assertIn(result["status"], ("collecting_baseline", "active"))
        self.assertIn("anomaly", result)


if __name__ == "__main__":
    unittest.main()
