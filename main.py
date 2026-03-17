import os

import httpx
from fastapi import FastAPI, HTTPException, Query

app = FastAPI(
    title="ieeFinRouting",
    description="Self-hosted geocoding and routing for Finland (Nominatim + OSRM)",
)

NOMINATIM_URL = os.getenv("NOMINATIM_URL", "http://nominatim:8080")
OSRM_URL = os.getenv("OSRM_URL", "http://osrm:5000")


def _geocode(street: str, city: str, postcode: str) -> tuple[float, float]:
    """Return (lat, lon) for a Finnish address via Nominatim, or raise HTTPException."""
    params = {
        "format": "json",
        "street": street,
        "city": city,
        "postalcode": postcode,
        "countrycodes": "fi",
        "limit": 1,
    }
    try:
        resp = httpx.get(f"{NOMINATIM_URL}/search", params=params, timeout=10)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Nominatim unreachable: {e}")

    results = resp.json()
    if not results:
        raise HTTPException(
            status_code=404,
            detail=f"Address not found: {street}, {postcode} {city}",
        )
    return float(results[0]["lat"]), float(results[0]["lon"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/geocode")
def geocode(
    street: str = Query(..., description="Street name and number, e.g. Kauppakatu 10"),
    city: str = Query(..., description="City name, e.g. Jyväskylä"),
    postcode: str = Query(..., description="Finnish postal code, e.g. 40100"),
):
    lat, lon = _geocode(street, city, postcode)
    return {"lat": lat, "lon": lon}


@app.get("/route")
def route(
    from_street: str = Query(...),
    from_city: str = Query(...),
    from_postcode: str = Query(...),
    to_street: str = Query(...),
    to_city: str = Query(...),
    to_postcode: str = Query(...),
):
    from_lat, from_lon = _geocode(from_street, from_city, from_postcode)
    to_lat, to_lon = _geocode(to_street, to_city, to_postcode)

    coords = f"{from_lon},{from_lat};{to_lon},{to_lat}"
    try:
        resp = httpx.get(
            f"{OSRM_URL}/route/v1/driving/{coords}",
            params={"overview": "false"},
            timeout=10,
        )
        resp.raise_for_status()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"OSRM unreachable: {e}")

    data = resp.json()
    if data.get("code") != "Ok" or not data.get("routes"):
        raise HTTPException(status_code=404, detail="No route found between the given addresses")

    r = data["routes"][0]
    return {
        "distance_m": round(r["distance"]),
        "distance_km": round(r["distance"] / 1000, 2),
        "duration_s": round(r["duration"]),
        "duration_min": round(r["duration"] / 60, 1),
    }
