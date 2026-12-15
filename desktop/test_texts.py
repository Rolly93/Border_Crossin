"""python -m unittest discover -s desktop -p "test_*.py" (no necesita el resto del programa)."""

import string
import unittest

import texts


def _fields(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


class TextsTest(unittest.TestCase):
    def test_same_keys(self):
        self.assertEqual(set(texts.TEXTS["es"]), set(texts.TEXTS["en"]))

    def test_same_variables(self):
        for key, spanish in texts.TEXTS["es"].items():
            with self.subTest(key=key):
                self.assertEqual(_fields(spanish), _fields(texts.TEXTS["en"][key]))

    def test_language_switch(self):
        try:
            texts.set_language("en-US")
            self.assertEqual(texts.t("tray.quit"), "Exit")
            texts.set_language("es")
            self.assertEqual(texts.t("notice.copied", text="x"), "Copiado: x")
        finally:
            texts.set_language("es")


if __name__ == "__main__":
    unittest.main()
