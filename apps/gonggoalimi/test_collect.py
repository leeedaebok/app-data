"""python -m unittest apps/gonggoalimi/test_collect.py"""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import collect as c

T = datetime.now(c.KST).date()


def rows(ids, days):
    return [{"pbanc_sn": i, "biz_pbanc_nm": str(i), "pbanc_rcpt_end_dt": (T + timedelta(days)).strftime("%Y%m%d")} for i in ids]


class Guard(unittest.TestCase):
    def run_main(self, old, new):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "notices.json"
            if old is not None:
                out.write_text(json.dumps({"notices": old}), encoding="utf-8")
            with mock.patch.object(c, "OUT", out), mock.patch.object(c, "ROOT", Path(t)), mock.patch.object(c, "collect", return_value=(new, 1)):
                try:
                    c.main()
                except SystemExit:
                    return "중단"
                return json.loads(out.read_text(encoding="utf-8"))["count"]

    def test_year_end(self):      # 60건이 어제 마감, 42건 생존 + 2건 신규 (2027-01-02 실제)
        self.assertEqual(self.run_main(rows(range(60), -1) + rows(range(100, 142), 5), rows(range(100, 144), 5)), 44)

    def test_live_vanished(self):
        old = rows(range(100), 5)
        self.assertEqual(self.run_main(old, rows(range(60), 5)), "중단")
        self.assertEqual(self.run_main(old, rows(range(500, 600), 5)), "중단")      # 건수는 같고 내용이 통째로 바뀜
        self.assertEqual(self.run_main(old, rows(range(70), 5)), 70)

    def test_first_and_empty(self):
        self.assertEqual(self.run_main(None, rows(range(3), 5)), 3)
        self.assertEqual(self.run_main(rows(range(3), -1), rows(range(9, 11), 5)), 2)
        self.assertEqual(self.run_main(rows(range(3), 5), []), "중단")


if __name__ == "__main__":
    unittest.main()
