import os
import sys
import unittest
from itertools import product

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from union_find import connected_component_labeling


def count_labels(labels):
    return {
        value
        for row in labels
        for value in row
        if value != 0
    }


class TestUnionFindCCL(unittest.TestCase):

    def test_all_background(self):
        img = [[0, 0, 0], [0, 0, 0]]
        labels, n = connected_component_labeling(img, 4)
        self.assertEqual(n, 0)
        self.assertEqual(count_labels(labels), set())

    def test_single_pixel(self):
        img = [[1]]
        labels, n = connected_component_labeling(img, 4)
        self.assertEqual(n, 1)
        self.assertEqual(labels, [[1]])

    def test_four_isolated_pixels(self):
        img = [
            [1, 0, 1],
            [0, 0, 0],
            [1, 0, 1],
        ]
        _, n4 = connected_component_labeling(img, 4)
        _, n8 = connected_component_labeling(img, 8)
        self.assertEqual(n4, 4)
        self.assertEqual(n8, 4)

    def test_diagonal_chain(self):
        img = [
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1],
        ]
        _, n4 = connected_component_labeling(img, 4)
        _, n8 = connected_component_labeling(img, 8)
        self.assertEqual(n4, 3)
        self.assertEqual(n8, 1)

    def test_solid_square(self):
        img = [
            [1, 1, 1],
            [1, 1, 1],
            [1, 1, 1],
        ]
        _, n4 = connected_component_labeling(img, 4)
        _, n8 = connected_component_labeling(img, 8)
        self.assertEqual(n4, 1)
        self.assertEqual(n8, 1)

    def test_multiple_components(self):
        img = [
            [1, 1, 0, 0, 1, 1],
            [1, 1, 0, 0, 1, 1],
            [0, 0, 0, 0, 0, 0],
            [1, 1, 1, 1, 1, 1],
        ]
        _, n = connected_component_labeling(img, 4)
        self.assertEqual(n, 3)

    def test_label_consistency(self):
        img = [
            [1, 1, 1, 0, 0],
            [1, 0, 1, 0, 1],
            [1, 1, 1, 0, 1],
            [0, 0, 0, 1, 1],
        ]
        labels, n = connected_component_labeling(img, 8)
        for r, c in product(range(len(img)), range(len(img[0]))):
            if labels[r][c] != 0:
                self.assertEqual(img[r][c], 1)
        self.assertEqual(len(count_labels(labels)), n)

    def test_minimal_diagonal(self):
        img = [[1, 0], [0, 1]]
        _, n4 = connected_component_labeling(img, 4)
        _, n8 = connected_component_labeling(img, 8)
        self.assertEqual(n4, 2)
        self.assertEqual(n8, 1)

    def test_invalid_connectivity(self):
        with self.assertRaises(ValueError):
            connected_component_labeling([[1, 0]], 6)

    def test_empty_image(self):
        labels, n = connected_component_labeling([], 4)
        self.assertEqual(labels, [])
        self.assertEqual(n, 0)

    def test_invalid_pixel_value(self):
        with self.assertRaises(ValueError):
            connected_component_labeling([[0, 2]], 4)

    def test_non_rectangular_image(self):
        with self.assertRaises(ValueError):
            connected_component_labeling([[1, 0], [1]], 4)


if __name__ == "__main__":
    unittest.main()
