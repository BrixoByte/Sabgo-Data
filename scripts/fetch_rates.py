#!/usr/bin/env python3
"""Fetch CROZAX rates and rewrite rates.json in the app's schema.

Safety: rates.json is only rewritten after a successful, validated fetch.
If the source is down or returns bad data, the last-good file stays in place.
"""
import datetime as dt
import json
import pathlib
import sys
import urllib.request

SOURCE_URL = "https://crozax.com/api/v1/rates"
OUT = pathlib.Path(__file__).resolve().parent.parent / "rates.json"
USER_AGENT = "SabGo-data/1.0 (+https://github.com/BrixoByte/sabgo-data)"


def fetch():
    req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def normalise(src, fetched_at):
    tola = src["gold"]["pkr_per_tola"]
    om = src.get("open_market", {})
    fuel = src["fuel"]
    out = {
        "schema": 1,
        "updated_at": src["updated"],
        "fetched_at": fetched_at,
        "source": {"name": "CROZAX", "url": "https://crozax.com", "terms_url": "https://crozax.com/press#api"},
        "gold": {"unit": "PKR per tola", "pkr_per_tola": {k: tola[k] for k in ("24k", "22k", "21k", "18k") if k in tola}},
        "silver": {"pkr_per_tola": src["silver"]["pkr_per_tola"]},
        "currency": {
            "usd_interbank": src["usd_pkr_interbank"],
            "open_market_date": om.get("date", ""),
            "open_market": om.get("rates", []),
        },
        "fuel": {"date": fuel.get("date", ""), "unit": "PKR per litre", "petrol": fuel["petrol_per_litre"], "diesel": fuel["diesel_per_litre"]},
    }
    # Sanity checks: refuse obviously broken data instead of publishing it.
    if not (out["gold"]["pkr_per_tola"].get("24k", 0) > 0 and out["currency"]["usd_interbank"] and out["fuel"]["petrol"]):
        raise ValueError("required fields missing or zero")
    return out


def main():
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        data = normalise(fetch(), now)
    except Exception as exc:  # network, JSON or schema problem: keep last-good file
        print(f"Source unavailable, keeping last-good rates.json: {exc}", file=sys.stderr)
        return 1

    if OUT.exists():
        old = json.loads(OUT.read_text(encoding="utf-8"))
        if {k: v for k, v in old.items() if k != "fetched_at"} == {k: v for k, v in data.items() if k != "fetched_at"}:
            print("No change in rates.")
            return 0

    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.name} (source updated {data['updated_at']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
