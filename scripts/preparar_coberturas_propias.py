"""Prepara fuentes propias y, si se solicita, el recorte global de WorldCover.

Ejemplo: python scripts/preparar_coberturas_propias.py --input-root ~/Downloads
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from coberturas import (crop_native, make_preparation_grid, plot_cover,
                        prepare_cover, save_json, sha256)
import pandas as pd
import rasterio as rio
from rasterio.warp import transform_bounds


def build_package(records):
    package = ROOT / "outputs/paquetes_coberturas/coberturas_propias_roi.zip"
    package.parent.mkdir(parents=True, exist_ok=True)
    # La misma estructura completa del proyecto, sin cachés ni productos de ejecución.
    paths=[ROOT/p for p in ["README.md","LEEME_CDSE_coberturas.md","requirements.txt","requirements-dev.txt",".gitignore"]]
    registry=json.loads((ROOT/"config/notebooks.json").read_text())["notebooks"]
    paths += [ROOT/r["file"] for r in registry]
    for folder in ["src","scripts","config","docs","assets","tests","utilidades","data/roi","data/reference",".github"]:
        paths += [p for p in (ROOT/folder).rglob("*") if p.is_file()
                  and "__pycache__" not in p.parts and ".ipynb_checkpoints" not in p.parts]
    for row in records:
        if not (ROOT / row["path"]).is_file():
            raise FileNotFoundError(f"Recorte del catálogo no disponible: {row['path']}")
    with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(set(paths)): z.write(p, p.relative_to(ROOT))
    print("Paquete:", package, f"({package.stat().st_size / 1e6:.1f} MB)")


def export_reference(folder,source):
    """Solo recorte nativo y procedencia; los productos a 30 m siguen siendo caché local."""
    dest=ROOT/"data/reference/coberturas"/source["dataset_id"]/source["roi_id"]
    dest.mkdir(parents=True,exist_ok=True)
    for name in ["land_cover_native.tif","source_inventory.json"]:shutil.copy2(folder/name,dest/name)
    if (folder/"source_metadata").exists():shutil.copytree(folder/"source_metadata",dest/"source_metadata",dirs_exist_ok=True)
    m=json.loads((folder/"aligned/manifest.json").read_text())
    reference=dict(dataset_id=source["dataset_id"],roi_id=source["roi_id"],year=int(source["year"]),
                   native_sha256=sha256(dest/"land_cover_native.tif"),legend=source["legend"],
                   legend_sha256=sha256(ROOT/source["legend"]),coverage=m["coverage"],
                   roi_area_ha=m["roi_area_ha"],grid=m["grid"],
                   areas_source=pd.read_csv(folder/"aligned/areas_source.csv").to_dict("records"))
    save_json(dest/"preparacion.json",reference)
    return dest/"land_cover_native.tif"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-root", type=Path, default=Path.home() / "Downloads")
    parser.add_argument("--dataset", action="append", help="dataset_id; repetir para varias fuentes")
    parser.add_argument("--no-zip", action="store_true")
    parser.add_argument("--package-only", action="store_true", help="Empaqueta productos existentes sin reprocesarlos")
    args = parser.parse_args()
    if args.package_only:
        build_package(pd.read_csv(ROOT/"config/coberturas_catalogo_preparado.csv",keep_default_na=False).to_dict("records"))
        return
    registry = json.loads((ROOT / "config/coberturas_fuentes.json").read_text())
    sources = [s for s in registry["sources"] if (s["dataset_id"] in args.dataset if args.dataset else s.get("acquisition","archivo")=="archivo")]
    if not sources or (args.dataset and set(args.dataset) - {s["dataset_id"] for s in sources}):
        parser.error("Identificador de fuente desconocido")
    records, inventory = [], []
    for s in sources:
        key = s["dataset_id"]
        acquisition = None
        if s.get("acquisition")=="worldcover_s3":
            from worldcover import acquire_worldcover
            source,acquisition = acquire_worldcover(ROOT/s["roi_path"],ROOT/"data/downloads/worldcover/v200/2021")
        else:
            source = args.input_root / s["relative_input"]
        if not source.is_file():
            raise FileNotFoundError(f"{key}: falta {source}")
        print(f"Preparando {key} para {s['roi_id']}...", flush=True)
        folder = ROOT / "data/processed/coberturas" / key / s["roi_id"]
        roi_mask, context_mask, context = make_preparation_grid(ROOT / s["roi_path"], folder / "grid")
        with rio.open(source) as ds:
            item = {**s, "source_sha256":sha256(source), "bytes":source.stat().st_size,
                    "crs":str(ds.crs), "shape":[ds.height,ds.width], "resolution":list(ds.res),
                    "bounds":list(ds.bounds), "bounds_wgs84":list(transform_bounds(ds.crs,"EPSG:4326",*ds.bounds)),
                    "nodata":ds.nodata, "dtype":ds.dtypes[0], "blocks":list(ds.block_shapes[0]),
                    "note":"Grilla nueva de preparación; no se atribuye a una ejecución CDSE histórica"}
        inventory.append(item)
        if acquisition is not None:
            item["acquisition"]=acquisition
        native = crop_native(source, context, folder / "land_cover_native.tif")
        legend = ROOT / s["legend"]
        result = prepare_cover(native, legend, roi_mask, context_mask, folder / "aligned",
                               dataset_id=key, year=s["year"])
        if acquisition is not None and result["unmapped_codes"]:
            raise ValueError("WorldCover contiene códigos fuera de su leyenda fijada; no se registra el recorte")
        save_json(folder / "source_inventory.json", item)
        sidecars = folder / "source_metadata"
        sidecars.mkdir(exist_ok=True)
        if acquisition is not None:
            save_json(sidecars/"worldcover_provenance.json",acquisition)
        # Solo leyendas/metadatos pequeños; no duplicar el ráster nacional ni el vector completo.
        for p in source.parent.iterdir():
            if p.suffix.lower() in (".qml", ".qmd", ".xml", ".tfw", ".dbf", ".cpg") and p.stat().st_size < 100_000:
                shutil.copy2(p, sidecars / p.name)
        reference=export_reference(folder,s)
        fig = plot_cover(folder / "aligned", ROOT / s["roi_path"], folder / "mapa_grupos.png",
                         context_mask_path=context_mask, title=s["name"])
        import matplotlib.pyplot as plt
        plt.close(fig)
        records.append(dict(dataset_id=key, name=s["name"], year=s["year"],
                            country_codes="|".join(s["country_codes"]), scope=s["scope"],
                            roi_id=s["roi_id"], path=str(reference.relative_to(ROOT)),
                            legend=s["legend"], code_field="", layer="",
                            coverage_roi_pct=result["coverage"]["roi"]["coverage_pct"],
                            mapped_roi_pct=result["coverage"]["roi"]["mapped_pct"],
                            status="preparado", qc_status=result["status"]))
        print(key, result["coverage"], "sin correspondencia:", result["unmapped_codes"], flush=True)
    catalog_path = ROOT / "config/coberturas_catalogo_preparado.csv"
    selected = {s["dataset_id"] for s in sources}
    if catalog_path.exists():
        previous = pd.read_csv(catalog_path, keep_default_na=False)
        records = previous[~previous.dataset_id.isin(selected)].to_dict("records") + records
    pd.DataFrame(records).to_csv(catalog_path, index=False)
    inventory_path = ROOT / "docs/verificacion/inventario_coberturas.json"
    if inventory_path.exists():
        previous_inventory = json.loads(inventory_path.read_text())
        inventory = [s for s in previous_inventory if s["dataset_id"] not in selected] + inventory
    save_json(inventory_path, inventory)
    if not args.no_zip:
        build_package(records)


if __name__ == "__main__":
    main()
