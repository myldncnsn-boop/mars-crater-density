"""Radius sweep: run crater_loop from several start radii on the same 500 random points.

Outputs experiments/run_<start>.csv for each start radius.
Coordinates follow Craters_query.py / the catalog: latitude in degrees [-90, 90],
longitude in degrees east [0, 360).
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXP_DIR.parent

# Craters_query.py loads the catalog via a relative path, so run from the project root.
os.chdir(PROJECT_ROOT)
sys.path.insert(0, str(PROJECT_ROOT))

from Craters_query import craters_within  # noqa: E402
from Craters_loop import crater_loop  # noqa: E402

SEED = 42
N_POINTS = 500
START_RADII = [60, 80, 100]
CAP_KM = 250


def random_points(n, seed):
    """Area-uniform points on the sphere: lon ~ U[0, 360), lat = arcsin(U[-1, 1])."""
    rng = np.random.default_rng(seed)
    lon = rng.uniform(0.0, 360.0, n)
    lat = np.degrees(np.arcsin(rng.uniform(-1.0, 1.0, n)))
    return lat, lon


def run_sweep(start, lats, lons):
    rows = []
    for i, (lat, lon) in enumerate(zip(lats, lons)):
        start_count = craters_within(lat, lon, start).shape[0]
        _density, status, final_radius, final_count = crater_loop(lat, lon, radius_km=start)
        rows.append({
            "point_id": i,
            "run_id": start,
            "lat": lat,
            "lon": lon,
            "start_count": start_count,
            "final_radius": final_radius,
            "final_count": final_count,
            "grew": final_radius > start,
            "hit_cap": final_radius >= CAP_KM,
            "insufficient": status == "Insufficient Craters",
        })
    return pd.DataFrame(rows)


def main():
    lats, lons = random_points(N_POINTS, SEED)
    for start in START_RADII:
        df = run_sweep(start, lats, lons)
        out = EXP_DIR / f"run_{start}.csv"
        df.to_csv(out, index=False)
        print(f"start={start:>3} km  grew={df.grew.sum():>3}  hit_cap={df.hit_cap.sum():>3}  "
            f"insufficient={df.insufficient.sum():>3}  -> {out.name}")


if __name__ == "__main__":
    main()
