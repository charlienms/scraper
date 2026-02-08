# Scraper de restaurantes Región del Biobío

Este proyecto genera una base de datos de restaurantes en la Región del Biobío (Chile) usando datos abiertos de **OpenStreetMap** a través de la API de Overpass. El resultado se exporta a **Excel** y **CSV** con nombre del restaurante, sitio web, teléfono, redes sociales y un enlace a Google Maps/Reviews.

## Requisitos

- Python 3.10+
- Dependencias:
  - requests
  - pandas
  - openpyxl

Instalación rápida:

```bash
pip install -r requirements.txt
```

## Uso

```bash
python scraper.py --output restaurantes_biobio.xlsx
```

Opcionalmente también puedes exportar CSV:

```bash
python scraper.py --output restaurantes_biobio.xlsx --csv restaurantes_biobio.csv
```

## Qué datos entrega

- `name`: nombre del restaurante.
- `website`: sitio web (si existe en OSM).
- `phone`: teléfono de contacto.
- `social_*`: redes sociales disponibles (Facebook/Instagram/X/WhatsApp).
- `google_maps_url`: enlace a Google Maps con búsqueda del restaurante.
- `osm_url`: enlace a la ficha de OpenStreetMap.
- `lat`, `lon`: coordenadas.

> Nota: Los datos dependen de lo que esté publicado en OpenStreetMap. Para resultados más completos puedes complementar con otras fuentes o ampliar la consulta.

## Consideraciones

- La API de Overpass puede tardar algunos minutos dependiendo de la carga.
- Si deseas agregar más tipos de locales (cafeterías, bares, etc.), puedes ajustar el filtro `amenity` en el script.
