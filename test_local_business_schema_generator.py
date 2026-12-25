#!/usr/bin/env python3
"""Tests for local_business_schema_generator."""

import json
import unittest

from local_business_schema_generator import (
    build_schema,
    parse_args,
    render,
    validate_country,
    validate_opening_hours,
    validate_phone,
    validate_url,
)


def make_schema(*extra):
    return build_schema(parse_args(["--name", "Harbour Cafe", *extra]))


class TestBuildSchema(unittest.TestCase):
    def test_minimal_schema(self):
        schema = make_schema()
        self.assertEqual(schema["@context"], "https://schema.org")
        self.assertEqual(schema["@type"], "LocalBusiness")
        self.assertEqual(schema["name"], "Harbour Cafe")
        self.assertNotIn("address", schema)

    def test_full_restaurant_schema(self):
        schema = make_schema(
            "--type", "Restaurant",
            "--url", "https://example.com",
            "--phone", "+356 7900 0000",
            "--street", "Triq il-Kbira 12",
            "--city", "Mosta",
            "--postal-code", "MST 1234",
            "--country", "mt",
            "--price-range", "€€",
            "--opening-hours", "Mo-Fr 11:00-23:00",
            "--opening-hours", "Sa-Su 11:00-00:00".replace("00:00", "23:30"),
            "--latitude", "35.9094",
            "--longitude", "14.4256",
            "--same-as", "https://www.facebook.com/example",
            "--same-as", "https://www.instagram.com/example",
        )
        self.assertEqual(schema["@type"], "Restaurant")
        self.assertEqual(schema["telephone"], "+356 7900 0000")
        self.assertEqual(schema["priceRange"], "€€")
        self.assertEqual(schema["address"]["addressCountry"], "MT")
        self.assertEqual(schema["address"]["addressLocality"], "Mosta")
        self.assertEqual(schema["geo"]["latitude"], 35.9094)
        self.assertEqual(len(schema["openingHours"]), 2)
        self.assertEqual(len(schema["sameAs"]), 2)

    def test_invalid_type_rejected(self):
        with self.assertRaises(ValueError):
            make_schema("--type", "Spaceship")

    def test_latitude_without_longitude_rejected(self):
        with self.assertRaises(ValueError):
            make_schema("--latitude", "35.9")

    def test_out_of_range_coordinates_rejected(self):
        with self.assertRaises(ValueError):
            make_schema("--latitude", "91", "--longitude", "14.4")
        with self.assertRaises(ValueError):
            make_schema("--latitude", "35.9", "--longitude", "181")

    def test_invalid_price_range_rejected(self):
        with self.assertRaises(ValueError):
            make_schema("--price-range", "cheap-ish")


class TestValidators(unittest.TestCase):
    def test_validate_url(self):
        self.assertEqual(validate_url("https://example.com/menu"), "https://example.com/menu")
        for bad in ("example.com", "ftp://example.com", "https://localhost", "not a url"):
            with self.assertRaises(ValueError):
                validate_url(bad)

    def test_validate_phone(self):
        self.assertEqual(validate_phone("+92 300 1234567"), "+92 300 1234567")
        for bad in ("call me", "123", "+356-ABC-3556"):
            with self.assertRaises(ValueError):
                validate_phone(bad)

    def test_validate_country(self):
        self.assertEqual(validate_country("pk"), "PK")
        for bad in ("Malta", "M", "M1", ""):
            with self.assertRaises(ValueError):
                validate_country(bad)

    def test_validate_opening_hours(self):
        self.assertEqual(validate_opening_hours("Mo-Fr 09:00-17:00"), "Mo-Fr 09:00-17:00")
        self.assertEqual(validate_opening_hours("Sa 10:00-14:00"), "Sa 10:00-14:00")
        for bad in ("Mon-Fri 9-5", "Mo-Fr 25:00-26:00", "09:00-17:00", "Mo-Fr 9am-5pm"):
            with self.assertRaises(ValueError):
                validate_opening_hours(bad)


class TestRender(unittest.TestCase):
    def test_script_wrapper_by_default(self):
        output = render(make_schema("--type", "HairSalon", "--city", "Lahore", "--country", "PK"))
        self.assertTrue(output.startswith('<script type="application/ld+json">'))
        self.assertTrue(output.endswith("</script>"))
        body = output.split("\n", 1)[1].rsplit("\n", 1)[0]
        self.assertEqual(json.loads(body)["@type"], "HairSalon")

    def test_json_only(self):
        output = render(make_schema(), json_only=True)
        self.assertNotIn("<script", output)
        self.assertEqual(json.loads(output)["name"], "Harbour Cafe")


if __name__ == "__main__":
    unittest.main()
