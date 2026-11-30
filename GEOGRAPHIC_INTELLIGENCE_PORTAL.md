# IndusSphere Pakistan — Geographic Intelligence Portal

## Included in this release

The hybrid Next.js website now includes an interactive geographic portal at `/geography`, with a compact reference map on the homepage. The map supports layer visibility, feature search, selection details, and a project catalogue served by FastAPI.

## Geographic layers

- Province / territory locator points (7)
- Simplified river paths (45)
- Simplified link-canal paths (8)
- River confluences (10)
- Dams / hydropower site locators (9)
- Barrages / headworks (17)
- Lake / reservoir locators (13)
- Desert locators (6)
- Forest locators (10)
- National-park locators (9)
- Glacier / cryosphere locators (7)
- Hydropower project records with source coordinates (17)
- Solar project records with source coordinates (30)

The current catalogue contains 188 geographic records. Counts are inventory records, not counts of unique physical assets or official administrative features.

## API endpoints

- `GET /api/v1/geography/layers` — layer inventory and record counts.
- `GET /api/v1/geography/features` — all geographic features.
- `GET /api/v1/geography/features?layer=lakes` — filter by one layer.
- `GET /api/v1/geography/features?layer=lakes,deserts` — filter by multiple layers.
- `GET /api/v1/geography/features?region=Punjab` — filter by region/name text.
- `GET /api/v1/geography/features?q=Attabad` — search feature names/descriptions.

## Local run

Terminal 1 (API, from repository root):

```bash
pip install -r api/requirements.txt
uvicorn api.main:app --reload --port 8000
```

Terminal 2 (website):

```bash
cd web
npm install
npm run dev
```

Open `http://localhost:3000/geography`. The frontend reads `NEXT_PUBLIC_API_URL` from `web/.env.example` (copy to `.env.local` for local overrides). If the API is unavailable, it falls back to the bundled `web/public/geography_catalog.json`.

## Data integrity and current limitations

- The geographic catalogue is assembled from existing IndusSphere inventories and curated coordinates in `interactive_pakistan_map.py`.
- Province and territory symbols are representative locator points. They are **not** administrative boundary polygons.
- River and canal traces are simplified display paths. They are **not** surveyed river centre-lines, canal alignments, or engineering design geometry.
- Lake, desert, forest, park, glacier, dam, barrage, hydropower and solar markers are representative locations or source-record coordinates. Point markers do not describe the full spatial extent of those features.
- A SEBAL ET raster is not fabricated. The current map is prepared for a future authentic Google Earth Engine export or user-uploaded geospatial layer, with metadata, projection and date information.
- Some project datasets include neighbouring-basin or cross-border project records. Their inclusion is for contextual inventory mapping and does not establish legal status, treaty compliance, operating status, or independently verified coordinates.

## Next GIS enhancement

Add authoritative, properly licensed GeoJSON/GeoPackage layers for national, provincial and district boundaries; validated river/canal centre-lines; reservoir/lake polygons; desert/forest/park extents; and project footprints. Each spatial layer should carry source, version/date, coordinate reference system, scale/accuracy and license metadata. Only then should polygon boundaries or extent-based area statistics be displayed.
