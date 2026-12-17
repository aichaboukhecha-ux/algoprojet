import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import interface as ui


class TestInterface(unittest.TestCase):

    def test_brief_example_all_algorithms(self):
        results = ui.compare(ui.BRIEF_EXAMPLE, repeat=1)
        self.assertEqual(len(results), 6)
        for r in results:
            self.assertIsNone(r["error"])
            self.assertTrue(r["valid"], r["message"])
            self.assertEqual(r["components"], 4)
        self.assertTrue(all(ui.agreement(results).values()))

    def test_diagonal_differs_between_connectivities(self):
        image = [[1, 0], [0, 1]]
        results = ui.compare(image, repeat=1)
        for r in results:
            self.assertEqual(r["components"], 2 if r["connectivity"] == 4 else 1)

    def test_recursion_error_is_reported_not_raised(self):
        image = [[1] * 100 for _ in range(100)]
        r = ui.run_algorithm("recursive", image, 4)
        self.assertEqual(r["error"], "Recursion limit reached")

    def test_parse_image_text(self):
        self.assertEqual(ui.parse_image_text("1 0\n#.\n"), [[1, 0], [1, 0]])
        with self.assertRaises(ValueError):
            ui.parse_image_text("1 0\n1\n")
        with self.assertRaises(ValueError):
            ui.parse_image_text("1 2")

    def test_validate_image(self):
        with self.assertRaises(ValueError):
            ui.validate_image([])

    def test_spiral_and_varied_shapes_patterns(self):
        import image_generator as gen
        spiral = gen.generate_spiral_pattern(15, 15)
        for r in ui.compare(spiral, repeat=1):
            self.assertIsNone(r["error"])
            self.assertTrue(r["valid"])
            self.assertEqual(r["components"], 1)

        shapes = gen.generate_varied_shapes(10, 10)
        for r in ui.compare(shapes, repeat=1):
            self.assertIsNone(r["error"])
            self.assertTrue(r["valid"])
            self.assertEqual(r["components"], 7)


if __name__ == "__main__":
    unittest.main()
