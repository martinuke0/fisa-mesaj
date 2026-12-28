import unittest
from fisa_mesaj.core import run

class Tests(unittest.TestCase):
    def test_names_the_firm(self):
        result = run({"client": "Pop", "monthly_bill": 400, "net_lei": 30000, "year_one_lei": 2000, "kit_name": "Kit A", "kwp": 5}, {"firm": "Nord", "person": "Ana", "phone": "0700"})
        self.assertIn("Nord", result["text"])
        self.assertIn("Ana", result["text"])
        self.assertNotIn("din memorie", result["text"])

    def test_refuses_a_missing_price(self):
        result = run({"monthly_bill": 400}, {"firm": "Nord", "person": "Ana", "phone": ""})
        self.assertIn("din memorie", result["text"])

if __name__ == '__main__':
    unittest.main()
