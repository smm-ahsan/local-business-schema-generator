#!/usr/bin/env python3
"""Local Business Schema Generator: schema.org LocalBusiness JSON-LD for local SEO.

Generate valid schema.org JSON-LD structured data for a local business
(restaurant, cafe, hair salon, shop and more) so search engines can show
rich results with your address, phone number and opening hours.

Stdlib only. No dependencies, no network calls.
"""

import argparse
import json
import re
import sys
from urllib.parse import urlparse

# A practical subset of schema.org LocalBusiness subtypes.
# Full list: https://schema.org/LocalBusiness
BUSINESS_TYPES = [
    "LocalBusiness",
    "Restaurant",
    "CafeOrCoffeeShop",
    "Bakery",
    "BarOrPub",
    "FastFoodRestaurant",
    "HairSalon",
    "BeautySalon",
    "NailSalon",
    "Store",
    "ClothingStore",
    "ConvenienceStore",
    "GroceryStore",
    "ElectronicsStore",
    "FurnitureStore",
    "JewelryStore",
    "PetStore",
    "SportingGoodsStore",
    "AutoRepair",
    "Dentist",
    "Physician",
    "Pharmacy",
    "Optician",
    "RealEstateAgent",
    "TravelAgency",
    "Hotel",
    "Gym",
    "DryCleaningOrLaundry",
    "Plumber",
    "Electrician",
    "LegalService",
    "AccountingService",
    "ProfessionalService",
    "HomeAndConstructionBusiness",
]

# schema.org openingHours format, e.g. "Mo-Fr 09:00-17:00" or "Sa 10:00-14:00"
DAY = r"(?:Mo|Tu|We|Th|Fr|Sa|Su)"
OPENING_HOURS_RE = re.compile(
    rf"^{DAY}(?:-{DAY})?(?:,{DAY}(?:-{DAY})?)*\s+"
    r"(?:[01]\d|2[0-3]):[0-5]\d-(?:[01]\d|2[0-3]):[0-5]\d$"
)
PHONE_RE = re.compile(r"^\+?[\d\s\-()]{6,20}$")
COUNTRY_RE = re.compile(r"^[A-Za-z]{2}$")
PRICE_RANGE_RE = re.compile(r"^(?:[$€£]{1,4}|[A-Za-z]{3}\s?\d[\d.,]*\s?-\s?\d[\d.,]*)$")


def validate_url(value, field="--url"):
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc or "." not in parsed.netloc:
        raise ValueError(
            f"{field} must be a full http(s) URL with a domain, e.g. https://example.com (got: {value!r})"
        )
    return value


def validate_phone(value):
    digits = re.sub(r"\D", "", value)
    if not PHONE_RE.match(value.strip()) or not (7 <= len(digits) <= 15):
        raise ValueError(
            f"--phone must look like a phone number with 7-15 digits, "
            f"ideally international format e.g. +356 7900 0000 (got: {value!r})"
        )
    return value.strip()


def validate_country(value):
    if not COUNTRY_RE.match(value.strip()):
        raise ValueError(
            f"--country must be a 2-letter ISO country code, e.g. MT for Malta, "
            f"PK for Pakistan, GB for the United Kingdom (got: {value!r})"
        )
    return value.strip().upper()


def validate_opening_hours(value):
    cleaned = " ".join(value.strip().split())
    if not OPENING_HOURS_RE.match(cleaned):
        raise ValueError(
            "--opening-hours must use schema.org format like 'Mo-Fr 09:00-17:00' "
            f"or 'Sa 10:00-14:00' (days Mo Tu We Th Fr Sa Su, 24-hour times) (got: {value!r})"
        )
    return cleaned


def validate_price_range(value):
    cleaned = value.strip()
    if not PRICE_RANGE_RE.match(cleaned):
        raise ValueError(
            "--price-range must be like '€€', '$$' or 'EUR 10-30' "
            f"(1-4 currency symbols, or a range) (got: {value!r})"
        )
    return cleaned


def build_schema(args):
    """Build the LocalBusiness dict from validated arguments."""
    if args.type not in BUSINESS_TYPES:
        raise ValueError(
            f"--type must be one of: {', '.join(BUSINESS_TYPES)} (got: {args.type!r})"
        )
    if (args.latitude is None) != (args.longitude is None):
        raise ValueError("--latitude and --longitude must be given together")
    if args.latitude is not None and not (-90 <= args.latitude <= 90):
        raise ValueError(f"--latitude must be between -90 and 90 (got: {args.latitude})")
    if args.longitude is not None and not (-180 <= args.longitude <= 180):
        raise ValueError(f"--longitude must be between -180 and 180 (got: {args.longitude})")

    schema = {
        "@context": "https://schema.org",
        "@type": args.type,
        "name": args.name.strip(),
    }
    if args.url:
        schema["url"] = validate_url(args.url)
    if args.phone:
        schema["telephone"] = validate_phone(args.phone)
    if args.price_range:
        schema["priceRange"] = validate_price_range(args.price_range)

    address = {"@type": "PostalAddress"}
    if args.street:
        address["streetAddress"] = args.street.strip()
    if args.city:
        address["addressLocality"] = args.city.strip()
    if args.postal_code:
        address["postalCode"] = args.postal_code.strip()
    if args.country:
        address["addressCountry"] = validate_country(args.country)
    if len(address) > 1:
        schema["address"] = address

    if args.latitude is not None:
        schema["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": args.latitude,
            "longitude": args.longitude,
        }
    if args.opening_hours:
        schema["openingHours"] = [validate_opening_hours(h) for h in args.opening_hours]
    if args.same_as:
        schema["sameAs"] = [validate_url(u, field="--same-as") for u in args.same_as]
    return schema


def render(schema, json_only=False):
    body = json.dumps(schema, indent=2, ensure_ascii=False)
    if json_only:
        return body
    return f'<script type="application/ld+json">\n{body}\n</script>'


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="local_business_schema_generator.py",
        description=(
            "Generate schema.org LocalBusiness JSON-LD structured data for local SEO. "
            "Paste the output into your website <head> so Google can show rich results "
            "with your address, phone and opening hours."
        ),
        epilog=(
            "Example: python3 local_business_schema_generator.py --name 'Harbour Cafe' "
            "--type Restaurant --url https://example.com --phone '+356 7900 0000' "
            "--street 'Triq il-Kbira' --city Mosta --postal-code 'MST 1234' --country MT "
            "--price-range '€€' --opening-hours 'Mo-Su 11:00-23:00'"
        ),
    )
    parser.add_argument("--name", required=True, help="business name, e.g. 'Harbour Cafe'")
    parser.add_argument(
        "--type",
        default="LocalBusiness",
        help=f"schema.org business type (default: LocalBusiness). Choices: {', '.join(BUSINESS_TYPES)}",
    )
    parser.add_argument("--url", help="website URL, e.g. https://example.com")
    parser.add_argument("--phone", help="phone number, ideally international, e.g. '+356 7900 0000'")
    parser.add_argument("--street", help="street address, e.g. 'Triq il-Kbira 12'")
    parser.add_argument("--city", help="city or locality, e.g. Mosta or Lahore")
    parser.add_argument("--postal-code", help="postal code, e.g. 'MST 1234'")
    parser.add_argument("--country", help="2-letter ISO country code, e.g. MT, PK, GB")
    parser.add_argument("--price-range", help="price range like '€€', '$$' or 'EUR 10-30'")
    parser.add_argument(
        "--opening-hours",
        action="append",
        metavar="HOURS",
        help="opening hours in schema.org format, e.g. 'Mo-Fr 09:00-17:00' (repeatable)",
    )
    parser.add_argument("--latitude", type=float, help="geo latitude, e.g. 35.9094 (needs --longitude)")
    parser.add_argument("--longitude", type=float, help="geo longitude, e.g. 14.4256 (needs --latitude)")
    parser.add_argument(
        "--same-as",
        action="append",
        metavar="URL",
        help="social/profile URL, e.g. your Facebook or Instagram page (repeatable)",
    )
    parser.add_argument(
        "--json-only",
        action="store_true",
        help="print only the JSON, without the <script> wrapper",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        schema = build_schema(args)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(render(schema, json_only=args.json_only))
    return 0


if __name__ == "__main__":
    sys.exit(main())
