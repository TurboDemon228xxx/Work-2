"""Проверка загрузки JSON и ошибок всех параметров."""

import json
import tempfile
import unittest
from pathlib import Path

from src.config import load_config


VALID = {
    "package": "requests",
    "repository": "https://pypi.org",
    "test_mode": False,
    "version": "2.32.3",
    "graph_image": "out/graph.png",
    "ascii_tree": False,
    "filter_substring": "",
}


class ConfigTests(unittest.TestCase):
    """Проверки настроек без обращения к сети."""

    def config_path(self):
        """Создать отдельный каталог для файла конфигурации."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return Path(directory.name) / "config.json"

    def load(self, path, **changes):
        """Записать параметры примера с заданными заменами."""
        path.write_text(json.dumps(VALID | changes), encoding="utf-8")
        return load_config(path)

    def test_valid(self):
        path = self.config_path()
        config = self.load(path)
        self.assertEqual(config.package, "requests")
        self.assertEqual(config.graph_image, path.parent / "out/graph.png")

    def test_each_invalid_parameter(self):
        path = self.config_path()
        cases = {
            "package": "../requests",
            "repository": "file:///repo",
            "test_mode": "no",
            "version": "latest",
            "graph_image": "graph.jpg",
            "ascii_tree": 1,
            "filter_substring": None,
        }
        for name, value in cases.items():
            with self.subTest(name=name), self.assertRaisesRegex(
                ValueError, name
            ):
                self.load(path, **{name: value})

    def test_remote_url_validation(self):
        path = self.config_path()
        config = self.load(path, repository="https://pypi.org/")
        self.assertEqual(config.repository, "https://pypi.org")
        for url in ("https://user@pypi.org", "https://pypi.org:wrong",
                    "https://pypi.org/#fragment", "https://pypi.org?q=1",
                    "https://pypi.org /"):
            with self.subTest(url=url), self.assertRaisesRegex(
                ValueError, "repository"
            ):
                self.load(path, repository=url)

    def test_missing_fixture(self):
        path = self.config_path()
        with self.assertRaisesRegex(ValueError, "repository"):
            self.load(path, test_mode=True, package="A", repository="absent")

    def test_local_path_relative_to_config(self):
        path = self.config_path()
        graph = path.parent / "repo.json"
        graph.write_text("{}", encoding="utf-8")
        config = self.load(path, test_mode=True, package="AA",
                           repository=graph.name)
        self.assertEqual(config.repository, graph)
