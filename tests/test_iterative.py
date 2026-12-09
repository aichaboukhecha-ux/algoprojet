import unittest

from iterative_dfs import ccl_iterative_dfs


class TestIterativeDFS(unittest.TestCase):

    def test_example_from_project_brief_4_connectivity(self):
        """Reproduce exactly the example given in the project brief."""
        image = [
            [1, 1, 0, 0, 1, 0],
            [1, 0, 0, 1, 1, 0],
            [0, 0, 0, 0, 0, 0],
            [1, 1, 0, 1, 0, 0],
            [0, 1, 0, 1, 1, 0],
        ]
        expected_labels = [
            [1, 1, 0, 0, 2, 0],
            [1, 0, 0, 2, 2, 0],
            [0, 0, 0, 0, 0, 0],
            [3, 3, 0, 4, 0, 0],
            [0, 3, 0, 4, 4, 0],
        ]
        labels, num_components = ccl_iterative_dfs(image, connectivity=4)

        self.assertEqual(labels, expected_labels)
        self.assertEqual(num_components, 4)

    def test_8_connectivity_merges_diagonal_pixels(self):
        """Three diagonal pixels: separate in 4-connectivity, one in 8-connectivity."""
        image = [
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1],
        ]
        labels4, n4 = ccl_iterative_dfs(image, connectivity=4)
        labels8, n8 = ccl_iterative_dfs(image, connectivity=8)

        self.assertEqual(n4, 3)
        self.assertEqual(n8, 1)
        self.assertEqual(labels8[0][0], labels8[1][1])
        self.assertEqual(labels8[1][1], labels8[2][2])

    def test_background_only(self):
        image = [[0, 0], [0, 0]]
        labels, n = ccl_iterative_dfs(image, connectivity=8)
        self.assertEqual(labels, [[0, 0], [0, 0]])
        self.assertEqual(n, 0)

    def test_single_foreground_pixel(self):
        labels, n = ccl_iterative_dfs([[1]], connectivity=4)
        self.assertEqual(labels, [[1]])
        self.assertEqual(n, 1)

    def test_empty_image(self):
        self.assertEqual(ccl_iterative_dfs([], connectivity=4), ([], 0))

    def test_invalid_connectivity(self):
        with self.assertRaises(ValueError):
            ccl_iterative_dfs([[1]], connectivity=6)

    def test_large_linear_component(self):
        """A 1 x N line must be a single component in both connectivities."""
        for N in (1, 10, 100, 500):
            image = [[1] * N]
            for conn in (4, 8):
                labels, n = ccl_iterative_dfs(image, connectivity=conn)
                self.assertEqual(n, 1)
                self.assertEqual(set(labels[0]), {1})


if __name__ == "__main__":
    unittest.main()