"""Recorded messages match the producers that would emit them, and expose the skew directly."""

import json
import unittest
from pathlib import Path

from payments import producer_v1, producer_v2, worker_v1, worker_v2, worker_v2_tolerant

MESSAGES = Path(__file__).resolve().parents[1] / "messages"


def load(name: str) -> dict:
    return json.loads((MESSAGES / name).read_text())


class RecordedMessages(unittest.TestCase):
    def test_recorded_messages_match_producers(self):
        self.assertEqual(load("delayed-v1-retry.json"), producer_v1.payment_authorized("p-retry-1", 1200))
        self.assertEqual(load("new-v2.json"), producer_v2.payment_authorized("p-new-1", 1200))

    def test_delayed_v1_retry_breaks_new_worker(self):
        with self.assertRaises(KeyError):
            worker_v2.process(load("delayed-v1-retry.json"), [])

    def test_new_message_breaks_rolled_back_worker(self):
        with self.assertRaises(KeyError):
            worker_v1.process(load("new-v2.json"), [])

    def test_tolerant_worker_settles_both(self):
        ledger = []
        worker_v2_tolerant.process(load("delayed-v1-retry.json"), ledger)
        worker_v2_tolerant.process(load("new-v2.json"), ledger)
        self.assertEqual(ledger, [("p-retry-1", 1200), ("p-new-1", 1200)])


if __name__ == "__main__":
    unittest.main()
