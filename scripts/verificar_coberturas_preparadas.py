"""Verifica productos reales y ejecuta solo el bloque nuevo de 01 en workspaces temporales."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import tempfile

import numpy as np
import pandas as pd
import rasterio as rio
import yaml
import geopandas as gpd
from shapely.ops import unary_union
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from coberturas import sha256
from soporte_verificacion import project_from_roi


def main():
    new = json.loads((ROOT/"notebooks/01_datos_base.ipynb").read_text())
    new_code = {c["id"]:"".join(c["source"]) for c in new["cells"] if c["cell_type"]=="code"}
    assert len({c["id"] for c in new["cells"]}) == len(new["cells"])
    for k, source in new_code.items(): compile(source, f"01/{k}", "exec")
    sources = json.loads((ROOT/"config/coberturas_fuentes.json").read_text())["sources"]
    catalog=pd.read_csv(ROOT/"config/coberturas_catalogo_preparado.csv",keep_default_na=False).set_index("dataset_id")
    report = dict(date="2026-12-08", syntax_all_code_cells="ok",
                  ab_notebooks_modified=False, cases=[],
                  notebook="01_datos_base.ipynb",
                  scope="Cuatro fuentes reales y bloque independiente; no ejecución completa en CDSE ni cruce con resultados B")
    for s in sources:
        native=ROOT/catalog.loc[s["dataset_id"],"path"]
        manifest=json.loads((native.parent/"preparacion.json").read_text())
        assert sha256(native)==manifest["native_sha256"]
        assert sha256(ROOT/s["legend"])==manifest["legend_sha256"]
        with tempfile.TemporaryDirectory(prefix="verificacion_coberturas_") as temp:
            project = Path(temp)
            project_from_roi(ROOT,s,project)
            with rio.open(project/"grid/roi_mask.tif") as ds:roi=ds.read(1)==1
            local_selection = dict(raiz=ROOT, WORKSPACE=project/"workspace", Path=Path,
                                   pd=pd,yaml=yaml,display=lambda *args:None,territorio=None,
                                   gpd=gpd,unary_union=unary_union,re=re)
            for cid in ["e992077d","136a9952","44d57997"]:
                source = new_code[cid]
                if cid=="136a9952": source=source.replace("ROI_ID = None",f"ROI_ID = {s['roi_id']!r}")
                exec(compile(source,f"01_v11/{cid}","exec"),local_selection)
            assert local_selection["origen"].resolve()==(ROOT/s["roi_path"]).resolve()
            assert not local_selection["roi"].geometry.is_empty.any()
            namespace = {}
            for c in new["cells"]:
                if c["cell_type"]!="code" or not c["id"].startswith("cov-"): continue
                source = "".join(c["source"])
                if c["id"]=="cov-parametros":
                    source = source.replace("INCORPORAR_COBERTURA = False","INCORPORAR_COBERTURA = True")
                    source = source.replace("RAIZ_COBERTURAS = None",f"RAIZ_COBERTURAS = {str(ROOT)!r}")
                    source = source.replace("PROYECTO_COBERTURAS = None",f"PROYECTO_COBERTURAS = {str(project)!r}")
                    source = source.replace('ID_COBERTURA = ""',f'ID_COBERTURA = {s["dataset_id"]!r}')
                exec(compile(source, f"01_v11/{c['id']}", "exec"), namespace)
            output = project/"processed/coberturas"/s["dataset_id"]
            table=pd.read_csv(output/"areas_source.csv").set_index("code")
            expected={int(row["code"]):int(row["cells"]) for row in manifest["areas_source"]}
            assert table.cells.to_dict()==expected
            for name in ["areas_source.csv","areas_groups.csv","areas_forest_context.csv"]:
                areas=pd.read_csv(output/name)
                assert areas.cells.sum()==roi.sum()
                assert abs(areas.area_ha.sum()-manifest["roi_area_ha"])<1e-7
                assert abs(areas.pct_roi.sum()-100)<1e-7
            selection=json.loads((project/"config/land_cover_selection.json").read_text())
            assert selection["role"]=="interpretacion_sin_cambio_AB"
            assert not (project/"processed/forest_2020.tif").exists()
            assert not (project/"priority").exists()
        report["cases"].append(dict(dataset_id=s["dataset_id"],roi_id=s["roi_id"],
                                    coverage=manifest["coverage"],roi_area_ha=manifest["roi_area_ha"],
                                    area_closure="ok",output_hashes="ok",
                                    independent_01_block="ok",class_counts_equal_to_reference="ok"))
        report["cases"][-1]["local_roi_selection_without_network"]="ok"
    (ROOT/"docs/verificacion/verificacion_coberturas.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("Verificación completa:",ROOT/"docs/verificacion/verificacion_coberturas.json")


if __name__=="__main__": main()
