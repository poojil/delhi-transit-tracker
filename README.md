# Delhi transit tracker

A Strava-style web app for Delhi Metro and bus rides: plan a trip, record it by GPS (or log it after the ride), and export a shareable sticker.

- `site/`: the static app (`index.html`, plus `data.json`, the processed metro + bus network)
- `scripts/build_data.py`: builds `site/data.json` from the GTFS feeds

## Rebuild the network data

Unzip the DMRC feed into `gtfs/metro/` and the DTC/DIMTS bus feed into `gtfs/bus/`, then run:

```
GTFS_DIR=gtfs python3 scripts/build_data.py site/data.json
```

The raw feeds are not committed (see `.gitignore`); the bus feed alone is about 170 MB unpacked. Both come from the [Delhi Transport Stack](https://delhi.transportstack.in/).

## Run locally

```
python3 -m http.server -d site 8000
```

GPS needs HTTPS or `localhost`.

Data: DMRC static GTFS (Aug 2023), DTC + DIMTS static GTFS v32 (Oct 2026).
