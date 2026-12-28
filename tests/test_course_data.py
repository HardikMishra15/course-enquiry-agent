"""Tests for the CSV-backed retrieval functions in course_data.py.

These run without an API key: the data layer is plain Python, so the whole
catalogue contract can be checked offline.
"""

import unittest

import course_data


class TestLookup(unittest.TestCase):
    def test_known_id_returns_the_course(self):
        course = course_data.get_course_details("C105")
        self.assertIsNotNone(course)
        self.assertEqual(course["course_id"], "C105")

    def test_id_is_case_and_space_insensitive(self):
        self.assertEqual(
            course_data.get_course_details(" c105 ")["course_id"],
            course_data.get_course_details("C105")["course_id"],
        )

    def test_unknown_id_returns_none(self):
        self.assertIsNone(course_data.get_course_details("C999"))


class TestCategoryFilter(unittest.TestCase):
    def test_analytics_matches_the_catalogue(self):
        courses = course_data.list_courses("Analytics")
        self.assertEqual(len(courses), 4)
        self.assertTrue(all(c["category"] == "Analytics" for c in courses))

    def test_category_is_case_insensitive(self):
        self.assertEqual(
            len(course_data.list_courses("analytics")),
            len(course_data.list_courses("Analytics")),
        )

    def test_unknown_category_returns_empty(self):
        self.assertEqual(course_data.list_courses("Astrophysics"), [])


class TestRecommendation(unittest.TestCase):
    def test_every_result_fits_the_budget_and_level(self):
        courses = course_data.recommend_courses(7000, "Beginner")
        self.assertTrue(courses)
        for c in courses:
            self.assertLessEqual(c["fee_inr"], 7000)
            self.assertEqual(c["level"], "Beginner")
            self.assertGreater(c["seats_available"], 0)

    def test_results_are_sorted_cheapest_first(self):
        fees = [c["fee_inr"] for c in course_data.recommend_courses(20000, "Advanced")]
        self.assertEqual(fees, sorted(fees))

    def test_impossible_budget_returns_empty(self):
        self.assertEqual(course_data.recommend_courses(0, "Beginner"), [])


class TestCatalogue(unittest.TestCase):
    def test_catalogue_size_and_unique_ids(self):
        courses = course_data.COURSES
        self.assertEqual(len(courses), 20)
        ids = [c["course_id"] for c in courses]
        self.assertEqual(len(ids), len(set(ids)))

    def test_values_are_sane(self):
        for c in course_data.COURSES:
            self.assertGreater(c["fee_inr"], 0, c["course_id"])
            self.assertGreater(c["duration_hours"], 0, c["course_id"])
            self.assertGreaterEqual(c["seats_available"], 0, c["course_id"])


class TestFormatting(unittest.TestCase):
    def test_format_course_includes_the_fields_a_reader_needs(self):
        text = course_data.format_course(course_data.get_course_details("C105"))
        for field in ("C105", "Course name:", "Fee: Rs.", "Seats available:"):
            self.assertIn(field, text)


if __name__ == "__main__":
    unittest.main()
