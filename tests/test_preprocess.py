"""FP-07 data preservation, typed preparation and metrics edge cases."""
import unittest
import pandas as pd
from src.snapshot import EXPECTED_ROWS, EXPECTED_COLUMNS
from src.preprocess import load_data, read_raw, prepare_data
from src.metrics import select_scope, group_summary, town_ranking, annual_trend, relative_change, highest_price_details


class PreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = read_raw()
        cls.df = load_data()

    def test_rows_preserved_and_derived_schema(self):
        self.assertEqual(len(self.df), EXPECTED_ROWS)
        self.assertEqual(len(self.df.columns), 24)
        self.assertEqual(tuple(self.df.columns[:11]), EXPECTED_COLUMNS)
        self.assertEqual(self.df["source_row"].nunique(), EXPECTED_ROWS)
        self.assertEqual(int(self.raw.duplicated().sum()), 320)
        self.assertEqual(int(self.raw.duplicated(keep=False).sum()), 639)
        self.assertEqual(self.df["month"].nunique(), 120)
        self.assertEqual(self.df["town"].nunique(), 26)
        self.assertEqual(self.df["flat_type"].nunique(), 7)
        self.assertTrue(self.df["block"].astype("string").eq(self.raw["block"]).all())
        self.assertTrue(self.df["remaining_lease"].eq(self.raw["remaining_lease"]).all())
        self.assertTrue(self.df["price_per_sqm"].eq(self.df["resale_price"] / self.df["floor_area_sqm"]).all())

    def test_explicit_month_based_lease_bands(self):
        sample = self.raw.iloc[:4].copy()
        sample["remaining_lease"] = ["59 years 11 months", "60 years", "69 years 11 months", "80 years"]
        prepared = prepare_data(sample)
        self.assertEqual(prepared["remaining_lease_months"].tolist(), [719, 720, 839, 960])
        self.assertEqual(prepared["lease_band_start"].tolist(), [50, 60, 60, 80])

    def test_invalid_inputs_fail_instead_of_silent_dropping(self):
        cases = [("floor_area_sqm", "0"), ("resale_price", "nan"), ("month", "2026-13"),
                 ("remaining_lease", "60 years 12 months"), ("remaining_lease", "bad"),
                 ("lease_commence_date", "2099"), ("storey_range", "12 TO 01"), ("town", "")]
        for col, value in cases:
            with self.subTest(col=col, value=value):
                sample = self.raw.iloc[:1].copy()
                sample.loc[sample.index[0], col] = value
                with self.assertRaises(ValueError):
                    prepare_data(sample)

    def test_approximate_lease_flags_retained(self):
        self.assertEqual(int(self.df["lease_approx_flag"].sum()), 136)
        severe = self.df.loc[self.df["lease_approx_delta_months"].abs().gt(24)]
        self.assertEqual(severe["source_row"].tolist(), [206482])
        q4 = select_scope(self.df, years=[2026], towns=["TAMPINES"], flat_types=["4 ROOM"])
        self.assertEqual(int(q4["lease_approx_flag"].sum()), 0)

    def test_normalized_counts_and_minimum_n(self):
        scope = select_scope(self.df, years=[2026], flat_types=["4 ROOM"])
        summary = group_summary(scope, "town")
        self.assertEqual(summary["n"].sum(), 11316)
        self.assertTrue(summary["denominator"].eq(11316).all())
        self.assertAlmostEqual(summary["share_pct"].sum(), 100.0)
        ranked = town_ranking(scope)
        self.assertEqual(len(ranked), 25)
        self.assertTrue(ranked["n"].ge(30).all())
        self.assertTrue(ranked["denominator"].eq(11316).all())
        self.assertLess(ranked["share_pct"].sum(), 100.0)  # suppressed town stays in denominator

    def test_empty_scope_zero_denominator_and_nonadjacent_years(self):
        empty = select_scope(self.df, years=[])
        self.assertTrue(group_summary(empty, "town").empty)
        self.assertTrue(town_ranking(empty).empty)
        self.assertTrue(highest_price_details(empty).empty)
        self.assertTrue(annual_trend(empty).empty)
        self.assertIsNone(relative_change(1.0, 0))
        self.assertTrue(annual_trend(select_scope(self.df, years=[2017, 2019]))["change_pct"].isna().all())

    def test_all_highest_price_ties_are_kept(self):
        scope = self.df.iloc[:3].copy()
        scope["resale_price"] = [500.0, 500.0, 400.0]
        tied = highest_price_details(scope)
        self.assertEqual(tied["source_row"].tolist(), [1, 2])


if __name__ == "__main__":
    unittest.main()
