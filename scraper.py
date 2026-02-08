import argparse
import time
from urllib.parse import quote_plus

import pandas as pd
import requests

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = "biobio-restaurant-scraper/1.0"

SOCIAL_KEYS = [
    "contact:facebook",
    "contact:instagram",
    "contact:twitter",
    "contact:x",
    "contact:whatsapp",
]


def build_overpass_query() -> str:
    return """
    [out:json][timeout:180];
    area["name"="Región del Biobío"]["boundary"="administrative"]["admin_level"="4"]->.searchArea;
    (
      nwr["amenity"="restaurant"](area.searchArea);
    );
    out center tags;
    """.strip()


def overpass_request(query: str) -> dict:
    response = requests.post(
        OVERPASS_URL,
        data={"data": query},
        headers={"User-Agent": USER_AGENT},
        timeout=180,
    )
    response.raise_for_status()
    return response.json()


def build_google_maps_url(name: str, lat: float | None, lon: float | None) -> str:
    if lat is not None and lon is not None:
        return f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(name)}"


def build_osm_url(element_type: str, element_id: int) -> str:
    return f"https://www.openstreetmap.org/{element_type}/{element_id}"


def extract_social(tags: dict) -> dict:
    socials = {}
    for key in SOCIAL_KEYS:
        value = tags.get(key)
        if value:
            normalized_key = key.replace("contact:", "social_")
            socials[normalized_key] = value
    return socials


def parse_elements(elements: list[dict]) -> list[dict]:
    rows = []
    for element in elements:
        tags = element.get("tags", {})
        name = tags.get("name")
        if not name:
            continue
        lat = element.get("lat")
        lon = element.get("lon")
        if lat is None or lon is None:
            center = element.get("center", {})
            lat = center.get("lat")
            lon = center.get("lon")
        row = {
            "name": name,
            "website": tags.get("website") or tags.get("contact:website"),
            "phone": tags.get("phone") or tags.get("contact:phone"),
            "google_maps_url": build_google_maps_url(name, lat, lon),
            "osm_url": build_osm_url(element.get("type", "node"), element.get("id")),
            "lat": lat,
            "lon": lon,
        }
        row.update(extract_social(tags))
        rows.append(row)
    return rows


def write_outputs(rows: list[dict], output_path: str, csv_path: str | None) -> None:
    df = pd.DataFrame(rows)
    df = df.sort_values(by="name")
    df.to_excel(output_path, index=False)
    if csv_path:
        df.to_csv(csv_path, index=False)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scraper de restaurantes en la Región del Biobío usando OpenStreetMap.",
    )
    parser.add_argument(
        "--output",
        default="restaurantes_biobio.xlsx",
        help="Ruta del archivo Excel de salida.",
    )
    parser.add_argument(
        "--csv",
        default=None,
        help="Ruta opcional para exportar CSV.",
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=0.0,
        help="Segundos de espera antes de llamar a Overpass (para respetar rate limit).",
    )
    args = parser.parse_args()

    if args.sleep > 0:
        time.sleep(args.sleep)

    query = build_overpass_query()
    data = overpass_request(query)
    elements = data.get("elements", [])
    rows = parse_elements(elements)
    write_outputs(rows, args.output, args.csv)

    print(f"Registros guardados: {len(rows)}")
    print(f"Excel: {args.output}")
    if args.csv:
        print(f"CSV: {args.csv}")


if __name__ == "__main__":
    main()
