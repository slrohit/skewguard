"""The tests a typical PR adds. Both pass. Neither exercises a mixed-version state."""

import unittest

from payments import producer_v1, producer_v2, worker_v1, worker_v2


class HappyPath(unittest.TestCase):
    def test_current_release(self):
        ledger = []
        worker_v1.process(producer_v1.payment_authorized("p1", 1200), ledger)
        self.assertEqual(ledger, [("p1", 1200)])

    def test_new_release(self):
        ledger = []
        worker_v2.process(producer_v2.payment_authorized("p1", 1200), ledger)
        self.assertEqual(ledger, [("p1", 1200)])


if __name__ == "__main__":
    unittest.main()
