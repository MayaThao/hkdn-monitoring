
"""
N4.7 - RD-2 Heartbeat Core Unit Tests
Group 2 - Chung Tieu Phi
"""

import io
import json
import unittest
from datetime import datetime, timedelta, timezone
from http.client import IncompleteRead, BadStatusLine, LineTooLong
from unittest.mock import patch, MagicMock
from urllib.error import URLError, HTTPError

from monitoring.heartbeat.heartbeat_core import (
    OK,
    STALE,
    UNREACHABLE,
    classify_watchdog,
    check_heartbeat,
    HeartbeatState,
)


class TestHeartbeatCore(unittest.TestCase):

    def setUp(self):
        self.now = datetime.now(timezone.utc)

    def make_watchdog(self, age=30, state="active"):
        updated_time = self.now - timedelta(seconds=age)

        return {
            "labels": {
                "alertname": "Watchdog"
            },
            "status": {
                "state": state
            },
            "updatedAt": updated_time.isoformat(),
        }

    def test_01_watchdog_fresh(self):
        alerts = [self.make_watchdog(age=30)]

        self.assertEqual(
            classify_watchdog(alerts, now=self.now),
            OK,
        )

    def test_02_watchdog_at_threshold(self):
        alerts = [self.make_watchdog(age=150)]

        self.assertEqual(
            classify_watchdog(alerts, now=self.now),
            OK,
        )

    def test_03_watchdog_stale(self):
        alerts = [self.make_watchdog(age=151)]

        self.assertEqual(
            classify_watchdog(alerts, now=self.now),
            STALE,
        )

    def test_04_watchdog_missing(self):
        self.assertEqual(
            classify_watchdog([], now=self.now),
            STALE,
        )

    def test_05_watchdog_inactive(self):
        alerts = [
            self.make_watchdog(state="suppressed")
        ]

        self.assertEqual(
            classify_watchdog(alerts, now=self.now),
            STALE,
        )

    def test_06_updated_at_missing(self):
        alert = self.make_watchdog()
        del alert["updatedAt"]

        self.assertEqual(
            classify_watchdog([alert], now=self.now),
            STALE,
        )

    def test_07_invalid_timestamp(self):
        alert = self.make_watchdog()
        alert["updatedAt"] = "invalid-timestamp"

        self.assertEqual(
            classify_watchdog([alert], now=self.now),
            STALE,
        )

    def test_08_invalid_data(self):
        invalid_cases = [
            None,
            {},
            "invalid",
            [None],
            [{"labels": None}],
        ]

        for alerts in invalid_cases:
            with self.subTest(alerts=alerts):
                self.assertEqual(
                    classify_watchdog(
                        alerts,
                        now=self.now,
                    ),
                    STALE,
                )

    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_09_api_success(self, mock_urlopen):
        response = MagicMock()
        response.status = 200
        response.read.return_value = json.dumps(
            [self.make_watchdog()]
        ).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = (
            response
        )

        self.assertEqual(check_heartbeat(), OK)

    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_10_api_connection_error(self, mock_urlopen):
        mock_urlopen.side_effect = URLError(
            "Connection refused"
        )

        self.assertEqual(
            check_heartbeat(),
            UNREACHABLE,
        )

    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_11_api_timeout(self, mock_urlopen):
        mock_urlopen.side_effect = TimeoutError(
            "Request timed out"
        )

        self.assertEqual(
            check_heartbeat(),
            UNREACHABLE,
        )

    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_12_api_http_error(self, mock_urlopen):
        mock_urlopen.side_effect = HTTPError(
            url="http://localhost:9093/api/v2/alerts",
            code=503,
            msg="Service Unavailable",
            hdrs=None,
            fp=None,
        )

        self.assertEqual(
            check_heartbeat(),
            UNREACHABLE,
        )

    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_13_api_invalid_json(self, mock_urlopen):
        response = MagicMock()
        response.status = 200
        response.read.return_value = b"invalid-json"

        mock_urlopen.return_value.__enter__.return_value = (
            response
        )

        self.assertEqual(
            check_heartbeat(),
            STALE,
        )

    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_101_api_incomplete_read(self, mock_urlopen):
        response = MagicMock()
        response.status = 200
        response.read.side_effect = IncompleteRead(
            b'[{"labels":', 100
        )

        mock_urlopen.return_value.__enter__.return_value = (
            response
        )

        self.assertEqual(
            check_heartbeat(),
            UNREACHABLE,
        )




    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_105_api_http_error_closes_response(self, mock_urlopen):
        response = io.BytesIO(b"Service Unavailable")

        mock_urlopen.side_effect = HTTPError(
            url="http://localhost:9093/api/v2/alerts",
            code=503,
            msg="Service Unavailable",
            hdrs=None,
            fp=response,
        )

        self.assertEqual(
            check_heartbeat(),
            UNREACHABLE,
        )

        self.assertTrue(response.closed)


    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_106_api_bad_status_line(self, mock_urlopen):
        mock_urlopen.side_effect = BadStatusLine(
            "Invalid HTTP response"
        )

        self.assertEqual(
            check_heartbeat(),
            UNREACHABLE,
        )

    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    def test_107_api_line_too_long(self, mock_urlopen):
        mock_urlopen.side_effect = LineTooLong(
            "header line"
        )

        self.assertEqual(
            check_heartbeat(),
            UNREACHABLE,
        )


    def test_108_api_redirect_is_unreachable(self):
        from http.server import BaseHTTPRequestHandler, HTTPServer
        from threading import Thread

        requests = []

        class RedirectHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(self.path)

                if self.path.startswith("/api/v2/alerts"):
                    self.send_response(302)
                    self.send_header("Location", "/redirected")
                    self.end_headers()
                    return

                payload = json.dumps([{
                    "labels": {"alertname": "Watchdog"},
                    "status": {"state": "active"},
                    "updatedAt": datetime.now(timezone.utc).isoformat(),
                }]).encode("utf-8")

                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), RedirectHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()

        try:
            base_url = f"http://127.0.0.1:{server.server_port}"

            self.assertEqual(
                check_heartbeat(base_url=base_url),
                UNREACHABLE,
            )

            self.assertEqual(len(requests), 1)
            self.assertTrue(
                requests[0].startswith("/api/v2/alerts")
            )

        finally:
            server.shutdown()
            server.server_close()
            thread.join()


class TestHeartbeatState(unittest.TestCase):

    def setUp(self):
        self.state = HeartbeatState()
        self.now = datetime(
            2026, 12, 15, 9, 15, 0,
            tzinfo=timezone.utc,
        )

    def process(self, status, seconds=0):
        return self.state.process_result(
            status,
            now=self.now + timedelta(seconds=seconds),
        )

    def open_incident(self):
        self.process(OK, 0)
        self.process(UNREACHABLE, 30)
        self.process(STALE, 60)

        return self.process(UNREACHABLE, 90)

    def test_14_initial_ok(self):
        self.assertIsNone(self.process(OK))
        self.assertEqual(self.state.failure_count, 0)
        self.assertFalse(self.state.incident_active)

    def test_15_one_failure(self):
        self.assertIsNone(self.process(UNREACHABLE))
        self.assertEqual(self.state.failure_count, 1)

    def test_16_two_failures(self):
        self.process(UNREACHABLE, 0)

        self.assertIsNone(self.process(STALE, 30))
        self.assertEqual(self.state.failure_count, 2)
        self.assertFalse(self.state.incident_active)

    def test_17_three_failures_incident(self):
        event = self.open_incident()

        self.assertEqual(event["event"], "INCIDENT")
        self.assertEqual(event["failure_count"], 3)
        self.assertTrue(self.state.incident_active)

    def test_18_ok_resets_failure_count(self):
        self.process(UNREACHABLE, 0)
        self.process(STALE, 30)

        self.assertIsNone(self.process(OK, 60))
        self.assertEqual(self.state.failure_count, 0)
        self.assertFalse(self.state.incident_active)

    def test_19_no_duplicate_incident(self):
        self.open_incident()

        self.assertIsNone(
            self.process(UNREACHABLE, 120)
        )

        self.assertTrue(self.state.incident_active)

    def test_20_failure_type_changes(self):
        self.open_incident()

        self.assertIsNone(self.process(STALE, 120))
        self.assertIsNone(self.process(UNREACHABLE, 150))
        self.assertTrue(self.state.incident_active)
        self.assertEqual(self.state.failure_count, 5)

    def test_21_reminder_not_due(self):
        self.open_incident()

        self.assertIsNone(
            self.process(UNREACHABLE, 1889)
        )

    def test_22_reminder_due(self):
        self.open_incident()

        event = self.process(UNREACHABLE, 1890)

        self.assertEqual(event["event"], "REMINDER")
        self.assertTrue(self.state.incident_active)

        # Do not send another reminder immediately.
        self.assertIsNone(
            self.process(UNREACHABLE, 1920)
        )

    def test_23_recovery(self):
        self.open_incident()

        event = self.process(OK, 120)

        self.assertEqual(event["event"], "RECOVERY")
        self.assertEqual(self.state.failure_count, 0)
        self.assertFalse(self.state.incident_active)

    def test_24_no_duplicate_recovery(self):
        self.open_incident()
        self.process(OK, 120)

        self.assertIsNone(self.process(OK, 150))

    def test_25_new_incident_after_recovery(self):
        self.open_incident()
        self.process(OK, 120)

        self.assertIsNone(
            self.process(UNREACHABLE, 150)
        )

        self.assertIsNone(
            self.process(STALE, 180)
        )

        event = self.process(UNREACHABLE, 210)

        self.assertEqual(event["event"], "INCIDENT")
        self.assertEqual(event["failure_count"], 3)

    def test_26_last_ok_timestamp(self):
        event = self.open_incident()

        self.assertEqual(
            event["last_ok"],
            self.now.isoformat(),
        )

    def test_27_incident_duration(self):
        self.open_incident()

        event = self.process(OK, 120)

        self.assertEqual(
            event["duration_seconds"],
            90,
        )

    def test_28_invalid_status(self):
        with self.assertRaises(ValueError):
            self.process("INVALID")

if __name__ == "__main__":
    unittest.main()
