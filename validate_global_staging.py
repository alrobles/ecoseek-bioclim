#!/usr/bin/env python3
"""Validar staging global 1/120: 40 dirs (1986-2025), 760 TIFF bioNN_YEAR.tif, sin vacios,
shape (43200,20880), res 0.0083333333, CRS EPSG:4326 en 1986/bio01 y 2025/bio19."""
import sys, os, re
import rasterio
from rasterio.crs import CRS

BASE = "/media/reumanlab/TOSHIBA_EXT/biostaging-global-1986-2025"
errors = []

# 1) Directorios exactos 1986..2025
dirs = sorted(d for d in os.listdir(BASE) if os.path.isdir(os.path.join(BASE, d)))
expected_dirs = [str(y) for y in range(1986, 2026)]
if dirs != expected_dirs:
    errors.append(f"DIRS: esperados 40 ({expected_dirs[0]}..{expected_dirs[-1]}), encontrados {len(dirs)}: {dirs[:5]}...{dirs[-3:]}")
else:
    print(f"DIRS OK: {len(dirs)} ({dirs[0]}..{dirs[-1]})")

# 2) 760 TIFF con nombre bioNN_YEAR.tif y no vacios
pat = re.compile(r"^bio(0[1-9]|1[0-9])_(\d{4})\.tif$")
count = 0
empty = []
badname = []
for y in expected_dirs:
    yd = os.path.join(BASE, y)
    if not os.path.isdir(yd):
        continue
    files = sorted(os.listdir(yd))
    if len(files) != 19:
        errors.append(f"{y}: {len(files)} archivos (esperado 19)")
    for f in files:
        fp = os.path.join(yd, f)
        if not pat.match(f):
            badname.append(fp)
            continue
        if os.path.getsize(fp) == 0:
            empty.append(fp)
        count += 1
print(f"TIFF totales: {count}")
if badname:
    errors.append(f"NOMBRES MAL: {badname[:5]} ... ({len(badname)})")
if empty:
    errors.append(f"VACIOS: {empty[:5]} ... ({len(empty)})")

# 3) rasterio: shape/res/CRS en 1986/bio01_1986.tif y 2025/bio19_2025.tif
# Producto global 1/120: 43200 COLUMNAS x 20880 FILAS -> rasterio shape=(rows, cols)=(20880, 43200)
expected_shape = (20880, 43200)
expected_res = (0.0083333333, 0.0083333333)
for y, bio in [("1986", "bio01_1986.tif"), ("2025", "bio19_2025.tif")]:
    fp = os.path.join(BASE, y, bio)
    try:
        with rasterio.open(fp) as ds:
            shape = ds.shape
            res = (round(ds.res[0], 10), round(ds.res[1], 10))
            crs = ds.crs
            ok_shape = shape == expected_shape
            ok_res = abs(res[0] - 0.0083333333) < 1e-6 and abs(res[1] - 0.0083333333) < 1e-6
            ok_crs = crs is not None and crs.to_epsg() == 4326
            print(f"{fp}: shape={shape} res={res} crs={crs} -> shape_ok={ok_shape} res_ok={ok_res} crs_ok={ok_crs}")
            if not (ok_shape and ok_res and ok_crs):
                errors.append(f"RASTER {fp}: shape={shape} res={res} crs={crs}")
    except Exception as e:
        errors.append(f"RASTER ERROR {fp}: {e!r}")

if errors:
    print("\n=== ERRORES ===")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("\nVALIDACION GLOBAL: OK")