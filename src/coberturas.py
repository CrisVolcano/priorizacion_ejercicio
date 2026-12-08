"""Preparación e interpretación de cartografía categórica propia.

Los productos son auxiliares: nunca escriben forest_2020.tif ni resultados A/B.
Dependencias: las mismas bibliotecas geoespaciales del Código 01.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio as rio
from rasterio.features import geometry_mask, rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import Window, from_bounds
from shapely.geometry import mapping

NODATA = 65535
GROUPS = {
    0: ("Clase sin correspondencia", "#d81b60"),
    1: ("Bosque según la leyenda", "#28783b"),
    2: ("Plantación forestal explícita", "#7aa64c"),
    3: ("Cultivos anuales / ciclo corto", "#d7a14a"),
    4: ("Cultivos permanentes", "#a87842"),
    5: ("Pastos / pasturas según la leyenda", "#e6d879"),
    6: ("Mosaico agropecuario", "#ddba93"),
    7: ("Matorral / vegetación secundaria", "#a9b68d"),
    8: ("Vegetación herbácea de uso no confirmado", "#cbd6aa"),
    9: ("Sabana / ecosistema abierto específico", "#b5c690"),
    10: ("Humedal / vegetación inundable", "#7fb8ae"),
    11: ("Agua", "#4696cb"),
    12: ("Asentamiento / infraestructura", "#b66c70"),
    13: ("Suelo expuesto / arenal / roca", "#c2bdb4"),
    14: ("Acuicultura / salinera", "#9fb8d7"),
    15: ("Extracción minera", "#987b9e"),
    16: ("Suelo desnudo / impermeable sin separación", "#a8a5a0"),
    17: ("Cultivo específico de régimen no homologado", "#c99b67"),
    18: ("Cobertura arbórea de uso no identificado", "#387b69"),
    19: ("Cultivos sin detalle del sistema productivo", "#dba13b"),
    20: ("Musgos y líquenes", "#b5c59a"),
    21: ("Nieve / hielo permanente", "#cce9ef"),
    22: ("Manglares según la fuente", "#42958b"),
    255: ("Sin información de la fuente", "#e8e8e8"),
}
FOREST = {
    0: "Otra clase (puede contener árboles)",
    1: "Clase de bosque sin plantación explícita",
    2: "Plantación forestal explícita",
    3: "Condición forestal indeterminada",
    255: "Sin información o correspondencia",
}


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def save_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def read_legend(path):
    table = pd.read_csv(path, keep_default_na=False)
    required = {"code", "label", "group", "forest_status", "note", "color"}
    if not required <= set(table):
        raise ValueError(f"La leyenda necesita {sorted(required)}")
    for field in ("code", "group", "forest_status"):
        values = pd.to_numeric(table[field], errors="raise")
        if not np.isfinite(values).all() or not np.equal(values, np.floor(values)).all():
            raise ValueError(f"{field}: los códigos deben ser enteros")
        table[field] = values.astype(int)
    if table.code.duplicated().any() or not table.code.between(0, NODATA - 1).all():
        raise ValueError("Códigos originales duplicados o fuera de 0–65534")
    if not set(table.group) <= (set(GROUPS) - {255}):
        raise ValueError("Grupo operativo desconocido")
    if not set(table.forest_status) <= set(FOREST):
        raise ValueError("Estado forestal desconocido")
    return table


def _profile(crs, transform, shape, dtype="uint16", nodata=NODATA):
    return dict(driver="GTiff", count=1, crs=crs, transform=transform,
                height=shape[0], width=shape[1], dtype=dtype, nodata=nodata,
                tiled=True, compress="deflate", BIGTIFF="IF_SAFER")


def _write(path, array, crs, transform, nodata, tags=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.tif")
    try:
        with rio.open(temporary, "w", **_profile(crs, transform, array.shape,
                                                str(array.dtype), nodata)) as dst:
            dst.write(array, 1)
            dst.update_tags(**(tags or {}))
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def make_preparation_grid(roi_path, folder, resolution=30, buffer_m=5000):
    """Grilla de preparación, NO una ejecución histórica ni un nuevo modelo."""
    if resolution <= 0 or buffer_m < 0:
        raise ValueError("Resolución positiva y contexto no negativo requeridos")
    g = gpd.read_file(roi_path)
    if g.crs is None or g.empty:
        raise ValueError("ROI vacío o sin CRS")
    g = g[g.geometry.notna() & ~g.geometry.is_empty].copy()
    g.geometry = g.geometry.make_valid()
    crs = g.estimate_utm_crs()
    if crs is None:
        raise ValueError("No se pudo determinar una proyección métrica")
    roi = g.to_crs(crs).geometry.union_all()
    if roi.geom_type not in ("Polygon", "MultiPolygon"):
        raise ValueError("El ROI debe ser poligonal")
    # Disolver evita contar dos veces intersecciones de polígonos del ROI.
    ctx = roi.buffer(buffer_m)
    a, b, c, d = ctx.bounds
    a, b = math.floor(a / resolution) * resolution, math.floor(b / resolution) * resolution
    c, d = math.ceil(c / resolution) * resolution, math.ceil(d / resolution) * resolution
    shape = (round((d - b) / resolution), round((c - a) / resolution))
    if shape[0] * shape[1] > 25_000_000:
        raise ValueError("Grilla de preparación demasiado extensa")
    transform = from_origin(a, d, resolution, resolution)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, geom in (("roi", roi), ("context", ctx)):
        mask = rasterize([(geom, 1)], out_shape=shape, transform=transform,
                         fill=0, dtype="uint8", all_touched=False)
        _write(folder / f"{name}_mask.tif", mask, crs, transform, 255)
        p = folder / f"{name}.gpkg"
        p.unlink(missing_ok=True)
        gpd.GeoDataFrame({"name": [name]}, geometry=[geom], crs=crs).to_file(p, index=False)
    return folder / "roi_mask.tif", folder / "context_mask.tif", folder / "context.gpkg"


def crop_native(source, context_path, destination, margin_m=90):
    """Recorta por bloques sin cambiar códigos ni resolución; añade margen de lectura."""
    ctx = gpd.read_file(context_path)
    if ctx.crs is None or not ctx.crs.is_projected:
        raise ValueError("El contexto debe tener CRS métrico")
    ctx.geometry = ctx.geometry.buffer(margin_m)
    with rio.open(source) as src:
        if src.crs is None or src.count != 1:
            raise ValueError("Se necesita un ráster categórico de una banda y con CRS")
        projected = ctx.to_crs(src.crs)
        bb = projected.total_bounds
        if src.transform.b != 0 or src.transform.d != 0:
            raise ValueError("Fuente rotada: preparar primero una cuadrícula norte-arriba")
        w = from_bounds(*bb, transform=src.transform)
        x0, y0 = max(0, math.floor(w.col_off)), max(0, math.floor(w.row_off))
        x1, y1 = min(src.width, math.ceil(w.col_off + w.width)), min(src.height, math.ceil(w.row_off + w.height))
        if x1 <= x0 or y1 <= y0:
            raise ValueError("Fuente y contexto no se intersectan")
        window = Window(x0, y0, x1 - x0, y1 - y0)
        tr = src.window_transform(window)
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".tmp.tif")
        geoms = [mapping(x) for x in projected.geometry]
        try:
            with rio.open(temporary, "w", **_profile(src.crs, tr, (int(window.height), int(window.width)))) as dst:
                for _, block in dst.block_windows(1):
                    original = Window(block.col_off + x0, block.row_off + y0, block.width, block.height)
                    a = src.read(1, window=original, masked=True)
                    valid = ~np.ma.getmaskarray(a) & np.isfinite(a.data)
                    valid &= geometry_mask(geoms, out_shape=a.shape,
                                           transform=dst.window_transform(block), invert=True)
                    values = a.data[valid]
                    if values.size and (np.any(values != np.floor(values)) or values.min() < 0 or values.max() >= NODATA):
                        raise ValueError("La fuente contiene valores continuos o códigos incompatibles")
                    result = np.full(a.shape, NODATA, dtype="uint16")
                    result[valid] = values.astype("uint16")
                    dst.write(result, 1, window=block)
                dst.update_tags(original_source=Path(source).name,
                                original_nodata=str(src.nodata), source_sha256=sha256(source),
                                processing="Recorte nativo; sin reclasificación; margen de lectura")
            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)
    return destination


def _read_masks(roi_mask, context_mask):
    with rio.open(roi_mask) as ds:
        roi = ds.read(1)
        grid = (ds.crs, ds.transform, ds.shape)
    with rio.open(context_mask) as ds:
        if (ds.crs, ds.transform, ds.shape) != grid:
            raise ValueError("Máscaras de ROI y contexto desalineadas")
        context = ds.read(1)
    if not grid[0] or not grid[0].is_projected:
        raise ValueError("Se necesita una cuadrícula proyectada métrica")
    from pyproj import CRS
    axes = CRS.from_user_input(grid[0]).axis_info[:2]
    if not axes or any(abs(x.unit_conversion_factor - 1) > 1e-9 for x in axes):
        raise ValueError("La cuadrícula debe usar metros")
    if not set(np.unique(roi)) <= {0, 1} or not set(np.unique(context)) <= {0, 1}:
        raise ValueError("Las máscaras deben contener únicamente 0 y 1")
    if not roi.any() or np.any((roi == 1) & (context != 1)):
        raise ValueError("ROI vacío o no contenido en el contexto")
    return roi == 1, context == 1, grid


def _read_codes(source, grid, method, code_field=None, layer=None):
    crs, tr, shape = grid
    a = np.full(shape, NODATA, dtype="uint16")
    if Path(source).suffix.lower() in (".gpkg", ".shp", ".geojson", ".json"):
        if not code_field:
            raise ValueError("Indique code_field para una fuente vectorial")
        options = {"layer": layer} if layer else {}
        sample = gpd.read_file(source, rows=0, **options)
        if sample.crs is None:
            raise ValueError("Vector sin CRS")
        bounds = rio.transform.array_bounds(*shape, tr)
        bb = transform_bounds(crs, sample.crs, *bounds, densify_pts=41)
        g = gpd.read_file(source, bbox=bb, **options)
        if code_field not in g:
            raise ValueError(f"Campo inexistente: {code_field}")
        g = g[g.geometry.notna() & ~g.geometry.is_empty].copy()
        g.geometry = g.geometry.make_valid()
        g = g[g.geom_type.isin(["Polygon", "MultiPolygon"])].to_crs(crs)
        codes = pd.to_numeric(g[code_field], errors="raise")
        if codes.isna().any() or not np.isfinite(codes).all() or not np.equal(codes, np.floor(codes)).all() or not codes.between(0, NODATA - 1).all():
            raise ValueError("El campo de clase debe tener códigos enteros válidos")
        if len(g):
            from rasterio.enums import MergeAlg
            overlaps = rasterize([(x, 1) for x in g.geometry], out_shape=shape,
                                 transform=tr, fill=0, dtype="uint32", merge_alg=MergeAlg.add)
            if overlaps.max() > 1:
                raise ValueError("Polígonos solapados a escala de grilla: resolver antes de rasterizar")
            a = rasterize(zip(g.geometry, codes.astype(int)), out_shape=shape,
                          transform=tr, fill=NODATA, dtype="uint16", all_touched=False)
    else:
        with rio.open(source) as src:
            if src.crs is None or src.count != 1:
                raise ValueError("Fuente ráster sin CRS o con más de una banda")
            # Validar solamente la ventana necesaria antes de convertir Float32 categórico.
            bounds = rio.transform.array_bounds(*shape, tr)
            bb = transform_bounds(crs, src.crs, *bounds, densify_pts=41)
            w = from_bounds(*bb, transform=src.transform)
            x0, y0 = max(0, math.floor(w.col_off) - 2), max(0, math.floor(w.row_off) - 2)
            x1, y1 = min(src.width, math.ceil(w.col_off + w.width) + 2), min(src.height, math.ceil(w.row_off + w.height) + 2)
            if x1 <= x0 or y1 <= y0:
                return a
            for y in range(y0, y1, 1024):
                for x in range(x0, x1, 1024):
                    block = src.read(1, window=Window(x, y, min(1024, x1-x), min(1024, y1-y)), masked=True)
                    v = block.compressed()
                    if v.size and (not np.isfinite(v).all() or np.any(v != np.floor(v)) or v.min() < 0 or v.max() >= NODATA):
                        raise ValueError("Fuente continua o códigos fuera de rango; no se interpreta como clases")
            reproject(rio.band(src, 1), a, src_transform=src.transform, src_crs=src.crs,
                      src_nodata=src.nodata, dst_transform=tr, dst_crs=crs,
                      dst_nodata=NODATA, resampling=method, num_threads=2)
    return a


def _area_table(array, roi, labels, area_ha, nodata_code):
    codes, counts = np.unique(array[roi], return_counts=True)
    total = int(roi.sum())
    rows = [{"code": int(c), "label": labels.get(int(c), f"Clase {int(c)} sin correspondencia"),
             "cells": int(n), "area_ha": int(n) * area_ha,
             "pct_roi": 100 * int(n) / total,
             "source_nodata": int(c) == nodata_code}
            for c, n in zip(codes, counts)]
    assert sum(r["cells"] for r in rows) == total
    return pd.DataFrame(rows)


def prepare_cover(source, legend_path, roi_mask, context_mask, output_dir, *,
                  dataset_id, year, method="mode", code_field=None, layer=None, reuse=True):
    """Armoniza una fuente propia; conserva clase original, grupo y contexto forestal."""
    if method not in ("mode", "nearest"):
        raise ValueError("Para códigos categóricos use mode o nearest")
    source, legend_path, output_dir = Path(source), Path(legend_path), Path(output_dir)
    if not source.is_file():
        raise FileNotFoundError(source)
    year = int(year)
    if not 1900 <= year <= 2100:
        raise ValueError("Indique el año de referencia de la fuente")
    table = read_legend(legend_path)
    roi, context, grid = _read_masks(roi_mask, context_mask)
    crs, tr, shape = grid
    if tr.b or tr.d or tr.a <= 0 or tr.e >= 0:
        raise ValueError("La cuadrícula debe estar orientada al norte")
    output_dir.mkdir(parents=True, exist_ok=True)
    source_files = [source]
    if source.suffix.lower() == ".shp":
        source_files = [source.with_suffix(s) for s in (".shp", ".shx", ".dbf", ".prj", ".cpg") if source.with_suffix(s).exists()]
    signature_data = dict(version=1, dataset_id=dataset_id, year=year, method=method,
                          code_field=code_field, layer=layer,
                          source_hashes={p.name: sha256(p) for p in source_files},
                          legend_sha256=sha256(legend_path), roi_sha256=sha256(roi_mask),
                          context_sha256=sha256(context_mask), implementation_sha256=sha256(__file__))
    signature = hashlib.sha256(json.dumps(signature_data, sort_keys=True).encode()).hexdigest()
    manifest_path = output_dir / "manifest.json"
    if reuse and manifest_path.exists():
        previous = json.loads(manifest_path.read_text())
        if previous.get("signature") == signature and all((output_dir / f).exists() and sha256(output_dir / f) == h for f, h in previous.get("file_hashes", {}).items()) and previous.get("file_hashes"):
            return previous
    original = _read_codes(source, grid, getattr(Resampling, method), code_field, layer)
    original[~context] = NODATA
    if not np.any(roi & (original != NODATA)):
        raise ValueError("La fuente no tiene información válida dentro del ROI; elija otra fuente o prepare otro recorte")
    group_lut = np.zeros(NODATA + 1, dtype="uint8")
    forest_lut = np.full(NODATA + 1, 255, dtype="uint8")
    for row in table.itertuples():
        group_lut[row.code] = row.group
        forest_lut[row.code] = row.forest_status
    group_lut[NODATA] = 255
    groups, forest = group_lut[original], forest_lut[original]
    if not np.any(roi & (groups > 0) & (groups != 255)):
        raise ValueError("La leyenda no permite interpretar ninguna celda del ROI; revise las correspondencias")
    tags = dict(dataset_id=dataset_id, year=str(year), signature=signature,
                role="interpretacion; no modifica modelos A/B", resampling=method,
                source_name=source.name, legend_sha256=signature_data["legend_sha256"])
    files = []
    for name, arr, nd in (("land_cover_source.tif", original, NODATA),
                          ("land_use_groups.tif", groups, 255),
                          (f"forest_context_{year}.tif", forest, 255)):
        _write(output_dir / name, arr, crs, tr, nd, tags)
        files.append(name)
    area = abs(tr.a * tr.e) / 10000
    labels = dict(zip(table.code, table.label)); labels[NODATA] = "Sin información de la fuente"
    for name, arr, names, nd in (("areas_source.csv", original, labels, NODATA),
                                 ("areas_groups.csv", groups, {k:v[0] for k,v in GROUPS.items()}, 255),
                                 ("areas_forest_context.csv", forest, FOREST, 255)):
        _area_table(arr, roi, names, area, nd).to_csv(output_dir / name, index=False)
        files.append(name)
    table.to_csv(output_dir / "legend.csv", index=False); files.append("legend.csv")
    observed = set(map(int, np.unique(original[context]))) - {NODATA}
    unmapped = sorted(observed - set(table.code))
    coverage = {}
    for name, domain in (("roi", roi), ("context", context)):
        n = int(domain.sum()); valid = int(((original != NODATA) & domain).sum())
        interpreted = int((domain & (groups != 0) & (groups != 255)).sum())
        coverage[name] = dict(cells=n, source_valid_cells=valid,
                              coverage_pct=100 * valid / n if n else 0,
                              mapped_pct=100 * interpreted / n if n else 0)
    manifest = dict(signature=signature, **signature_data, source_path=str(source.resolve()),
                    legend_path=str(legend_path.resolve()),
                    grid=dict(crs=str(crs), transform=list(tr)[:6], shape=list(shape)),
                    status="revisar" if unmapped or coverage["roi"]["coverage_pct"] < 100 or coverage["roi"]["mapped_pct"] < coverage["roi"]["coverage_pct"] else "preparado",
                    unmapped_codes=unmapped, coverage=coverage,
                    roi_area_ha=int(roi.sum()) * area,
                    group_legend={str(k):v[0] for k,v in GROUPS.items()},
                    forest_legend=FOREST,
                    limitations=["Bosque por clases; no porcentaje de copa ni inventario de árboles.",
                                 "Las clases no modifican elegibilidad, criterios ni puntuaciones A/B.",
                                 "Remuestreo categórico: las áreas son cartográficas en la grilla destino.",
                                 "La fecha propia no sustituye la referencia forestal de 2020."],
                    file_hashes={name:sha256(output_dir / name) for name in files})
    save_json(manifest_path, manifest)
    return manifest


def covers_for_roi(root, catalog_path, roi_id):
    """Recortes registrados para el ROI exacto; nunca cambia de fuente por un fallo."""
    root = Path(root)
    table = pd.read_csv(catalog_path, keep_default_na=False)
    required = {"dataset_id", "name", "roi_id", "path", "legend", "year", "status"}
    if not required <= set(table):
        raise ValueError("Catálogo de coberturas incompleto; extraiga el paquete actualizado")
    table = table[table.status.eq("preparado") & table.roi_id.eq(str(roi_id))].copy()
    available = table.path.map(lambda p:(root/p).is_file()).astype(bool) & table.legend.map(lambda p:(root/p).is_file()).astype(bool)
    table = table.loc[available].copy()
    if table.dataset_id.duplicated().any():
        raise ValueError("Hay más de un recorte del mismo producto para este ROI; revise el catálogo")
    return table


def plot_cover(output_dir, roi_path=None, destination=None, context_mask_path=None, title=None):
    """Vista de grupos; la reducción de pantalla no se usa para contabilizar áreas."""
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    from rasterio.plot import plotting_extent
    output_dir = Path(output_dir)
    manifest = json.loads((output_dir / "manifest.json").read_text())
    with rio.open(output_dir / "land_use_groups.tif") as ds:
        scale = max(1, math.ceil(max(ds.shape) / 1500))
        a = ds.read(1, out_shape=(math.ceil(ds.height/scale), math.ceil(ds.width/scale)), resampling=Resampling.nearest)
        ext, crs = plotting_extent(ds), ds.crs
    context = np.ones(a.shape, dtype=bool)
    if context_mask_path:
        with rio.open(context_mask_path) as ds:
            if ds.crs != crs:
                raise ValueError("La máscara cartográfica no coincide con el CRS")
            context = ds.read(1, out_shape=a.shape, resampling=Resampling.nearest) == 1
    present = list(map(int, np.unique(a[context])))
    preview = np.zeros(a.shape, dtype="uint8")
    for i, c in enumerate(present): preview[a == c] = i
    preview = np.ma.masked_where(~context, preview)
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.imshow(preview, extent=ext, cmap=ListedColormap([GROUPS[c][1] for c in present]),
              norm=BoundaryNorm(np.arange(len(present)+1)-.5, len(present)), interpolation="nearest")
    if roi_path:
        gpd.read_file(roi_path).to_crs(crs).boundary.plot(ax=ax, color="#333333", linewidth=.8)
    handles = [Patch(color=GROUPS[c][1], label=GROUPS[c][0]) for c in present]
    if roi_path:
        handles.append(Line2D([0],[0],color="#333333",linewidth=.8,label="Límite del área de estudio"))
    ax.legend(handles=handles,
              loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8)
    ax.set(title=title or f"Usos y coberturas · {manifest['dataset_id']} · {manifest['year']}",
           xlabel="Este (m)", ylabel="Norte (m)")
    ax.set_aspect("equal"); fig.tight_layout()
    if destination: fig.savefig(destination, dpi=150, bbox_inches="tight")
    return fig
