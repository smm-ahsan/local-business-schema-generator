# Local Business Schema Generator - schema.org JSON-LD for Local SEO

A free, dependency-free Python CLI that generates **schema.org LocalBusiness JSON-LD structured data** for restaurants, cafes, hair salons, shops and other local businesses. Paste the output into your website `<head>` and help Google show rich results with your address, phone number, price range and opening hours. Built for small businesses doing local SEO in Malta, Pakistan or anywhere else.

## What it does

This local business schema generator turns simple command-line details into valid JSON-LD structured data. Search engines read that structured data to understand your business name, type, address, geo coordinates, opening hours and social profiles, which supports Google rich results and stronger local search visibility. Every input is validated first, so a typo in your opening hours, country code or URL gives a clear error instead of broken schema on your live site.

## Features

- Generates schema.org `LocalBusiness` JSON-LD, wrapped in `<script type="application/ld+json">` ready to paste
- 35 built-in business types: `Restaurant`, `CafeOrCoffeeShop`, `HairSalon`, `Store`, `Bakery`, `Dentist`, `Hotel`, `Gym` and more, validated against the list
- Full postal address with 2-letter ISO country code (for example `MT` for Malta, `PK` for Pakistan)
- Repeatable `--opening-hours` in schema.org format, for example `Mo-Fr 09:00-17:00`, with format validation
- Optional geo coordinates (`--latitude` and `--longitude`, range-checked)
- Repeatable `--same-as` links for your Facebook, Instagram and other profiles
- Price range support like `€€`, `$$` or `EUR 10-30`
- `--json-only` flag when you only want the raw JSON
- Clear validation errors for bad URLs, phone numbers, country codes and opening hours
- Python standard library only: no installs, no network calls

## Install

Requires Python 3.8 or newer. Clone the repo and run the script directly:

```bash
git clone https://github.com/smm-ahsan/local-business-schema-generator.git
cd local-business-schema-generator
python3 local_business_schema_generator.py --help
```

## Usage

Generate JSON-LD for a restaurant in Malta:

```bash
python3 local_business_schema_generator.py --name "Harbour Cafe" --type Restaurant --url https://example.com --phone "+356 7900 0000" --street "Triq il-Kbira 12" --city Mosta --postal-code "MST 1234" --country MT --price-range "€€" --opening-hours "Mo-Fr 11:00-23:00" --opening-hours "Sa-Su 11:00-23:30" --latitude 35.9094 --longitude 14.4256 --same-as https://www.facebook.com/example --same-as https://www.instagram.com/example
```

Real output:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Restaurant",
  "name": "Harbour Cafe",
  "url": "https://example.com",
  "telephone": "+356 7900 0000",
  "priceRange": "€€",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "Triq il-Kbira 12",
    "addressLocality": "Mosta",
    "postalCode": "MST 1234",
    "addressCountry": "MT"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": 35.9094,
    "longitude": 14.4256
  },
  "openingHours": [
    "Mo-Fr 11:00-23:00",
    "Sa-Su 11:00-23:30"
  ],
  "sameAs": [
    "https://www.facebook.com/example",
    "https://www.instagram.com/example"
  ]
}
</script>
```

A minimal salon example with raw JSON only:

```bash
python3 local_business_schema_generator.py --name "Glow Hair Salon" --type HairSalon --city Lahore --country PK --opening-hours "Mo-Sa 10:00-20:00" --json-only
```

See `examples/example-schema.html` for a complete page showing the JSON-LD inside the `<head>`. After adding schema to your site, test it with Google's Rich Results Test before relying on it.

## Tests

```bash
python3 -m unittest test_local_business_schema_generator -v
```

12 tests cover schema building, every validator, coordinate checks and both output formats.

## License

MIT License, Copyright (c) 2026 [SMM Ahsan](https://smmahsan.com). See [LICENSE](LICENSE).
