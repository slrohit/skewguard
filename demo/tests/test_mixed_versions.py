"""Version-skew tests: the cheapest checks that fail on the unsafe plan. These are what SkewGuard asks for."""

import unittest

from payments import producer_v1, producer_v2, worker_v1, worker_v2, worker_v2_tolerant


class NewProducerOldWorker(unittest.TestCase):
    def test_old_worker_cannot_read_new_event(self):
        with self.assertRaises(KeyError):
            worker_v1.process(producer_v2.payment_authorized("p1", 1200), [])


class OldEventNewWorker(unittest.TestCase):
    def test_new_worker_cannot_read_backlog_or_dlq_event(self):
        with self.assertRaises(KeyError):
            worker_v2.process(producer_v1.payment_authorized("p1", 1200), [])


class TolerantWorker(unittest.TestCase):
    def test_reads_both_shapes_identically(self):
        ledger = []
        worker_v2_tolerant.process(producer_v1.payment_authorized("p1", 1250), ledger)
        worker_v2_tolerant.process(producer_v2.payment_authorized("p2", 1250), ledger)
        self.assertEqual(ledger, [("p1", 1250), ("p2", 1250)])


if __name__ == "__main__":
    unittest.main()
