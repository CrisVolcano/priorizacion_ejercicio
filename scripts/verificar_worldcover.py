"""Comprueba el recorte real de CR y su consumo en 01/02/cruce B sin usar red.

El cruce B de este control usa prioridad sintética; no es un resultado territorial.
"""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import warnings
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")
import folium
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio as rio
import yaml

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from coberturas import covers_for_roi,save_json,sha256
from worldcover import acquire_worldcover
from soporte_verificacion import project_from_roi
from interpretacion_coberturas import (load_selected_cover,characterize_cover,
                                      cross_priority_by_cover,summarize_sites_by_cover,
                                      plot_priority_uses,add_folium_uses)


def main():
    dataset="worldcover_2021_v200";roi_id="cabecar_paso_puma"
    prepared=ROOT/"data/reference/coberturas"/dataset/roi_id
    original=json.loads((prepared/"preparacion.json").read_text())
    source=next(s for s in json.loads((ROOT/"config/coberturas_fuentes.json").read_text())["sources"] if s["dataset_id"]==dataset)
    notebook=json.loads((ROOT/"notebooks/01_datos_base.ipynb").read_text())
    report=dict(date="2026-12-08",dataset_id=dataset,roi_id=roi_id,
                scope="Recorte real WorldCover; prioridad sintética para comprobar cruce; ejecución local sin red")
    # Un cache válido debe funcionar con toda llamada HTTP bloqueada.
    with patch("requests.sessions.Session.request",side_effect=AssertionError("La rutina preparada no debe utilizar red")):
        cache=ROOT/"data/downloads/worldcover/v200/2021"
        if cache.exists() and any(cache.glob("*.tif")):
            raw,provenance=acquire_worldcover(ROOT/source["roi_path"],cache)
            report["offline_cache"]="ok";report["tiles"]=[r["tile"] for r in provenance["tiles"]]
            report["raw_source_sha256"]=sha256(raw)
        else:
            report["offline_cache"]="no requerida: se utiliza el recorte de referencia distribuido"
            report["native_reference_sha256"]=sha256(prepared/"land_cover_native.tif")
        with tempfile.TemporaryDirectory(prefix="worldcover_cdse_") as temp:
            project=Path(temp)
            project_from_roi(ROOT,source,project)
            with rio.open(project/"grid/roi_mask.tif") as ds:
                profile=ds.profile.copy();roi=ds.read(1)==1
            ns={}
            for c in notebook["cells"]:
                if c["cell_type"]!="code" or not c["id"].startswith("cov-"):continue
                text="".join(c["source"])
                if c["id"]=="cov-parametros":
                    text=text.replace("INCORPORAR_COBERTURA = False","INCORPORAR_COBERTURA = True")
                    text=text.replace("RAIZ_COBERTURAS = None",f"RAIZ_COBERTURAS = {str(ROOT)!r}")
                    text=text.replace("PROYECTO_COBERTURAS = None",f"PROYECTO_COBERTURAS = {str(project)!r}")
                exec(compile(text,"01_v11/"+c["id"],"exec"),ns)
            assert ns["cov_elegida"]["dataset_id"]==dataset
            assert ns["cov_catalogo"].dataset_id.tolist()==[dataset]
            report["matching_roi_and_automatic_preselection"]="ok"
            cover=load_selected_cover(project)
            counts=pd.read_csv(cover["folder"]/"areas_source.csv").set_index("code").cells.to_dict()
            assert counts=={int(r["code"]):int(r["cells"]) for r in original["areas_source"]}
            report["independent_01_and_original_codes"]="ok"
            control,fig=characterize_cover(cover,project/"reports/02_usos")
            import matplotlib.pyplot as plt
            plt.close(fig)
            report["02_characterization_without_network"]="ok"
            # Distribución artificial y explícita para comprobar conservación de áreas.
            classes=np.full(roi.shape,255,dtype="uint8");classes[roi]=2
            yy,xx=np.indices(roi.shape);high=roi&((yy+xx)%7==0);classes[high]=4
            state=np.where(roi,1,255).astype("uint8")
            src=project/"priority_synthetic";src.mkdir()
            for name,arr in [("classes.tif",classes),("state.tif",state)]:
                with rio.open(src/name,"w",**{**profile,"dtype":"uint8","nodata":255,"count":1}) as ds:ds.write(arr,1)
            before={p.name:sha256(p) for p in src.iterdir()}
            cross=cross_priority_by_cover(cover,src/"classes.tif",src/"state.tif",project/"cross")
            table=cross["group_table"].set_index("code")
            assert table.loc[18,"priority_ha"]>0 and table.loc[19,"priority_ha"]>0 and table.loc[8,"priority_ha"]>0
            assert not ({1,3,4,5}&set(table.index)),"La cobertura global se convirtió en usos no demostrados"
            assert np.isclose(table.priority_ha.sum(),int(high.sum())*.09)
            assert np.isclose(table.pct_total_priority.sum(),100)
            report["03B_global_classes_and_area_closure"]="ok"
            sites=gpd.read_file(project/"roi/roi_validado.gpkg")
            sites["sitio"]="B-CR-control"
            _,summaries=summarize_sites_by_cover(cover,src/"classes.tif",sites,project/"cross")
            assert summaries["B-CR-control"]["label"]=="Cobertura arbórea de uso no identificado"
            fig=plot_priority_uses(cover,cross,project/"roi/roi_validado.gpkg",project/"cross/mapa.png");plt.close(fig)
            m=folium.Map();add_folium_uses(m,cover,cross)
            assert "Cobertura arbórea de uso no identificado" in m.get_root().render()
            assert before=={p.name:sha256(p) for p in src.iterdir()}
            report["sites_map_html_and_input_preservation"]="ok"
            review=ROOT/"outputs/verificacion_worldcover";review.mkdir(parents=True,exist_ok=True)
            shutil.copy2(project/"cross/mapa.png",review/"cruce_sintetico_CR.png")
            # Un ID de otro ROI debe rechazarse antes de preparar o reemplazar la selección.
            selection_before=(project/"config/land_cover_selection.json").read_bytes()
            ns["ID_COBERTURA"]="pan_cobertura_uso_2021"
            code=next("".join(c["source"]) for c in notebook["cells"] if c["id"]=="cov-preparacion")
            try:exec(compile(code,"01_v11/cov-preparacion","exec"),ns)
            except ValueError:pass
            else:raise AssertionError("Se aceptó un recorte de otro ROI")
            assert selection_before==(project/"config/land_cover_selection.json").read_bytes()
            report["wrong_roi_rejected_without_replacing_selection"]="ok"
    report["coverage"]=original["coverage"];report["roi_area_ha"]=original["roi_area_ha"]
    save_json(ROOT/"docs/verificacion/verificacion_worldcover.json",report)
    print("WorldCover verificado:",ROOT/"docs/verificacion/verificacion_worldcover.json")


if __name__=="__main__":
    warnings.filterwarnings("ignore",message="FigureCanvasAgg is non-interactive")
    main()
