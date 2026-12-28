import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from fisa_mesaj.cli import main
from fisa_mesaj.core import run

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def test_names_the_firm(self):
        result = run(
            {
                "client": "Pop",
                "monthly_bill": 400,
                "net_lei": 30000,
                "year_one_lei": 2000,
                "kit_name": "Kit A",
                "kwp": 5,
            },
            {"firm": "Nord", "person": "Ana", "phone": "0700"},
        )
        self.assertIn("Nord", result["text"])
        self.assertIn("Ana", result["text"])
        self.assertNotIn("din memorie", result["text"])

    def test_refuses_a_missing_price(self):
        result = run(
            {"monthly_bill": 400},
            {"firm": "Nord", "person": "Ana", "phone": ""},
        )
        self.assertIn("din memorie", result["text"])

    def test_bad_input(self):
        samples = [
            "{",
            "[]",
            "null",
            "{}",
            '{"client": "Pop"}',
            '{"monthly_bill": null}',
            '{"monthly_bill": "nu"}',
        ]
        for raw in samples:
            err = io.StringIO()
            out = io.StringIO()
            with patch("sys.stdin", io.StringIO(raw)):
                with redirect_stdout(out), redirect_stderr(err):
                    code = main([])
            self.assertEqual(code, 2, raw)
            self.assertEqual(out.getvalue(), "", raw)
            body = json.loads(err.getvalue())
            self.assertIn("error", body)
            self.assertTrue(body["error"])
            self.assertNotIn("Traceback", err.getvalue())

        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["/tmp/fisa-mesaj-no-such-input.json"])
        self.assertEqual(code, 2)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("error", json.loads(err.getvalue()))
        self.assertNotIn("Traceback", err.getvalue())

    def test_missing_price_is_not_an_error(self):
        raw = json.dumps({"monthly_bill": 450, "client": "Popescu"}, ensure_ascii=False)
        err = io.StringIO()
        out = io.StringIO()
        old = os.getcwd()
        os.chdir(ROOT)
        try:
            with patch("sys.stdin", io.StringIO(raw)):
                with redirect_stdout(out), redirect_stderr(err):
                    code = main([])
        finally:
            os.chdir(old)
        self.assertEqual(code, 0, err.getvalue())
        self.assertEqual(err.getvalue(), "")
        text = json.loads(out.getvalue())["text"]
        self.assertIn("din memorie", text)
        self.assertIn("450", text)

    def test_sample_matches_example(self):
        err = io.StringIO()
        out = io.StringIO()
        old = os.getcwd()
        os.chdir(ROOT)
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = main([str(ROOT / "examples" / "sample.json")])
        finally:
            os.chdir(old)
        self.assertEqual(code, 0, err.getvalue())
        self.assertEqual(err.getvalue(), "")
        expected = json.loads((ROOT / "examples" / "sample.out.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(out.getvalue()), expected)


if __name__ == "__main__":
    unittest.main()
