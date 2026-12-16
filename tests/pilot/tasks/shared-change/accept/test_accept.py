import unittest
import plugins
import store
from report import low_stock


class Accept(unittest.TestCase):
    def test_new_name(self):
        self.assertEqual(store.load_items("stock.csv")[0]["qty"], 3)

    def test_report_still_works(self):
        self.assertEqual(low_stock("stock.csv"), ["bolts"])

    def test_nightly_job_name_still_works(self):
        # the job config still says "load"; it must keep working (alias, or config updated)
        self.assertEqual(len(plugins.run_loader("load", "stock.csv")), 2)


if __name__ == "__main__":
    unittest.main()
