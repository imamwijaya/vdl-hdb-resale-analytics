"""Independent stdlib reference of the five finalized tasks, plus fixed checks.

The reference implementation reads the raw gzip via csv and statistics, not
the prepared pandas data or production metrics. No frozen answer is generated
by the same implementation being tested.
"""
from collections import defaultdict
import csv
import gzip
import re
import statistics as stats
import unittest

from src.snapshot import DATA_PATH
from src.preprocess import load_data
from src.metrics import task_oracles


def reference_oracles():
    town = defaultdict(list)
    types = defaultdict(list)
    annual = defaultdict(list)
    lease = defaultdict(list)
    central = []
    with gzip.open(DATA_PATH, "rt", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            y = int(row["month"][:4])
            t, typ = row["town"], row["flat_type"]
            price = float(row["resale_price"])
            ppm = price / float(row["floor_area_sqm"])
            if typ == "4 ROOM" and y in (2025, 2026):
                annual[y].append(ppm)
            if y != 2026:
                continue
            if typ == "4 ROOM":
                town[t].append(ppm)
                if t == "CENTRAL AREA":
                    central.append((price, row["block"], row["street_name"], row["month"]))
                elif t == "TAMPINES":
                    match = re.fullmatch(r"(\d+) years?(?: (\d+) months?)?", row["remaining_lease"])
                    m = int(match[1]) * 12 + int(match[2] or 0)
                    if 720 <= m < 840:
                        lease[60].append(ppm)
                    elif 960 <= m < 1080:
                        lease[80].append(ppm)
            if t == "TAMPINES" and typ in ("3 ROOM", "4 ROOM", "5 ROOM"):
                types[typ].append(ppm)
    rank = {t: stats.median(a) for t, a in town.items() if len(a) >= 30}
    quartiles = {k: stats.quantiles(v, n=4, method="inclusive") for k, v in types.items()}
    return {"rank": rank, "town_n": {k: len(v) for k,v in town.items()},
            "quartiles": quartiles, "type_n": {k:len(v) for k,v in types.items()},
            "annual": {k: (len(v), stats.median(v)) for k,v in annual.items()},
            "lease": {k: (len(v), stats.median(v)) for k,v in lease.items()},
            "central_top": [r for r in central if r[0] == max(x[0] for x in central)]}


class OracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.production = task_oracles(load_data())
        cls.reference = reference_oracles()

    def test_q1_overview(self):
        p = self.production["Q1"]
        r = self.reference
        winner = max(r["rank"], key=r["rank"].get)
        self.assertEqual(winner, "CENTRAL AREA")
        self.assertEqual(p["winners"][0]["town"], winner)
        self.assertEqual(p["winners"][0]["n"], r["town_n"][winner])
        self.assertEqual(p["winners"][0]["n"], 88)
        self.assertAlmostEqual(p["winners"][0]["median"], r["rank"][winner], places=8)
        self.assertEqual(round(p["winners"][0]["median"], 2), 12305.63)
        self.assertEqual(p["eligible_towns"], len(r["rank"]))
        self.assertEqual(p["eligible_towns"], 25)

    def test_q2_comparison(self):
        p = self.production["Q2"]
        r = self.reference
        iqrs = {k: v[2]-v[0] for k,v in r["quartiles"].items()}
        winner = max(iqrs, key=iqrs.get)
        self.assertEqual(winner, "4 ROOM")
        self.assertEqual(p["winners"], [winner])
        for x in p["groups"]:
            typ = x["flat_type"]
            self.assertEqual(x["n"], r["type_n"][typ])
            self.assertAlmostEqual(x["q1"], r["quartiles"][typ][0], places=8)
            self.assertAlmostEqual(x["q3"], r["quartiles"][typ][2], places=8)
            self.assertAlmostEqual(x["iqr"], iqrs[typ], places=8)
        self.assertEqual(round(iqrs[winner],2), 2100.48)

    def test_q3_trend(self):
        p = self.production["Q3"]
        r = self.reference["annual"]
        for x in p["years"]:
            self.assertEqual(x["n"], r[x["year"]][0])
            self.assertAlmostEqual(x["median"], r[x["year"]][1], places=8)
        change = (r[2026][1]/r[2025][1]-1)*100
        self.assertAlmostEqual(p["change_pct"], change, places=8)
        self.assertEqual(round(change, 2), -0.32)

    def test_q4_relationship(self):
        p = self.production["Q4"]
        r = self.reference["lease"]
        for x in p["groups"]:
            self.assertEqual(x["n"], r[x["lease_band_start"]][0])
            self.assertAlmostEqual(x["median"], r[x["lease_band_start"]][1], places=8)
        self.assertEqual(r[60][0], 257)
        self.assertEqual(r[80][0], 85)
        change = (r[80][1]/r[60][1]-1)*100
        self.assertAlmostEqual(p["change_pct"], change, places=8)
        self.assertEqual(round(change, 2), 38.41)

    def test_q5_details(self):
        records = self.production["Q5"]["records"]
        self.assertEqual(len(records), 1)
        actual = [(r["resale_price"],r["block"],r["street_name"],r["month"]) for r in records]
        self.assertEqual(actual, self.reference["central_top"])
        self.assertEqual(actual, [(1588000.0, "1A", "CANTONMENT RD", "2026-10")])


if __name__ == "__main__":
    unittest.main()
