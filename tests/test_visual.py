"""Проверки Mermaid, ASCII и сохранения настоящего PNG."""

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from src.graph import Package
from src.png import graph_columns, save_png
from src.visual import ascii_tree, mermaid


def sample_graph():
    """Построить граф с циклом, общим узлом и листом."""
    a, b, c, d = map(Package, "ABCD")
    return {a: (b, c), b: (d,), c: (d,), d: (a,)}


class VisualTests(unittest.TestCase):
    """Проверить текстовый вывод и сохранённое изображение."""

    def test_ascii_tree(self):
        text = ascii_tree(sample_graph(), Package("A"))
        self.assertIn("A (cycle)", text)
        self.assertIn("D (shared)", text)
        self.assertTrue(text.isascii())

    def test_mermaid_keeps_cycle(self):
        text = mermaid(sample_graph())
        self.assertTrue(text.startswith("flowchart TD\n"))
        self.assertIn('n0["A"]', text)
        self.assertIn("n3 --> n0", text)

    def test_png_can_be_opened(self):
        graph = sample_graph()
        sizes = [len(column) for column in graph_columns(graph)]
        self.assertEqual(sizes, [1, 2, 1])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.png"
            save_png(graph, path)
            with Image.open(path) as image:
                self.assertEqual(image.format, "PNG")
                self.assertGreater(image.width, image.height)
                image.verify()
