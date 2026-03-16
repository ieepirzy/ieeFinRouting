# ieeFinRouting

A self-hosted geocoding and routing stack for Finland, built on OpenStreetMap data.
Provides a simple FastAPI endpoint for address-to-coordinates lookup and 
distance/travel time calculation between two Finnish addresses.

## Stack

- **Nominatim** — Address geocoding (OSM-based)
- **OSRM** — Route distance and travel time calculation
- **FastAPI** — Lightweight API layer

## Requirements

- Docker + Docker Compose
- Finland OSM extract (`.osm.pbf`) from [Geofabrik](https://download.geofabrik.de/europe/finland.html)
- Sufficient disk space (~10GB)

## Setup

1. Clone the repository
2. Place your `finland.osm.pbf` in the appropriate data directory (see docker-compose.yml)
3. Start the stack:
```bash
docker compose up
```

First run will import and process OSM data — this takes roughly 1-3 hours depending on hardware.

## Usage

Once running, the API is available at `http://localhost:PORT`.

### Geocode an address
```
GET /geocode?street=Kauppakatu 10&city=Jyväskylä&postcode=40100
```

### Get route between two addresses
```
GET /route?from=...&to=...
```

## Deployment

Designed for Portainer-based VPS deployment. Configure environment variables
directly in Portainer — no `.env` file required.

## License

MIT
