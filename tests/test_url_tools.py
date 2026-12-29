"""Small checks for the cleaning code. Every link here is made up or a well-known real site.
Run from the main folder:  python -m unittest discover tests
"""
import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent / "scripts"))
from urls_tools import clean, features, site


class TestClean(unittest.TestCase):
    def test_same_link_written_two_ways(self):
        self.assertEqual(clean("https://www.example.com/"), clean("http://example.com"))

    def test_email_is_hidden(self):
        self.assertNotIn("ravi@", clean("http://example.com/login?email=ravi@mail.com"))

    def test_broken_link_is_removed(self):
        self.assertIsNone(clean("hello"))


class TestSite(unittest.TestCase):
    def test_main_website(self):
        self.assertEqual(site("login.shop.example.com/a"), "example.com")


class TestFeatures(unittest.TestCase):
    def test_fake_brand(self):
        self.assertEqual(features("paypal-login.example.xyz/verify")["fake_brand"], 1)

    def test_real_brand_is_not_fake(self):
        self.assertEqual(features("paypal.com/signin")["fake_brand"], 0)

    def test_ip_address(self):
        self.assertEqual(features("203.0.113.5/bank")["has_ip"], 1)


if __name__ == "__main__":
    unittest.main()
