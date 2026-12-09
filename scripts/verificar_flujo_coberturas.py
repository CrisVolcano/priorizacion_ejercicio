"""Control funcional pequeño: notebooks oficiales y referencia numérica sintética.

Las prioridades son sintéticas para probar el software, no resultados de Culmí.
No descarga datos ni ejecuta 03A. Los mapas de revisión quedan en outputs/.
"""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import tempfile
import warnings

import matplotlib
matplotlib.use("Agg")
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio as rio
from rasterio.transform import from_origin
from shapely.geometry import box,LineString
from shapely.geometry import shape as geometry_shape
import yaml

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from coberturas import prepare_cover,save_json,sha256


def write(path,array,transform,nodata):
    path.parent.mkdir(parents=True,exist_ok=True)
    with rio.open(path,"w",driver="GTiff",height=array.shape[0],width=array.shape[1],count=1,
                  dtype=str(array.dtype),crs="EPSG:32616",transform=transform,nodata=nodata,
                  compress="deflate") as ds:ds.write(array,1)


def fixture(project):
    shape=(96,96);tr=from_origin(500000,1700000,30,30)
    yy,xx=np.indices(shape);roi=(yy>=24)&(yy<72)&(xx>=24)&(xx<72)
    for folder in ["config","grid","processed","roi"]:(project/folder).mkdir()
    write(project/"grid/roi_mask.tif",roi.astype("uint8"),tr,255)
    write(project/"grid/context_mask.tif",np.ones(shape,dtype="uint8"),tr,255)
    geom=box(500720,1697840,502160,1699280)
    gpd.GeoDataFrame({"name":["ROI sintético"]},geometry=[geom],crs=32616).to_file(project/"roi/roi_validado.gpkg",index=False)
    cfg=dict(roi_id="control_sintetico",country_code="HND",grid_id="control_sintetico",
             grid=dict(crs_wkt=rio.crs.CRS.from_epsg(32616).to_wkt(),crs="EPSG:32616",
                       height=96,width=96,transform=list(tr)[:6],buffer_m=720))
    (project/"config/project_config.yaml").write_text(yaml.safe_dump(cfg))
    rng=np.random.default_rng(20261208)
    loss=np.where(rng.random(shape)<.35,rng.integers(1,26,shape),0).astype("uint8")
    write(project/"processed/forest_loss_year.tif",loss,tr,255)
    write(project/"processed/hansen_datamask.tif",np.ones(shape,dtype="uint8"),tr,255)
    forest=((xx<32)&(yy<50))|((xx>60)&(yy>62))
    write(project/"processed/forest_2020.tif",forest.astype("uint8"),tr,255)
    write(project/"processed/tmf_transition.tif",np.full(shape,10,dtype="uint8"),tr,255)
    gpd.GeoDataFrame({"ORD_STRA":[2]},geometry=[LineString([(500700,1697800),(502200,1699350)])],crs=32616).to_file(project/"processed/rivers.gpkg",index=False)
    weights={"A":dict(A1=.2,A2=.25,A3=.15,A4=.15,A5=.1,A6=.15),
             "B":dict(B1=.3,B2=.2,B3=.2,B4=.2,B5=.1)}
    source=project/"priority/03A_multicriterio/control_sintetico"
    for model in ("A","B"):
        state=np.full(shape,255,dtype="uint8");state[roi]=1;state[roi&forest]=0
        state[roi&(yy==48)&(xx<50)]=2
        cls=np.full(shape,255,dtype="uint8");cls[state==1]=(((yy+xx)//9)%5+1)[state==1]
        index=np.full(shape,-9999,dtype="float32");index[state==1]=(.1+.2*(cls[state==1].astype(float)-1)).astype("float32")
        write(source/f"mascaras/MC01_{model}_efectiva.tif",state,tr,255)
        write(source/f"modelos/MC05_{model}_clases.tif",cls,tr,255)
        write(source/f"modelos/MC04_{model}_indice.tif",index,tr,-9999)
        for criterion,w in weights[model].items():
            contribution=np.where(state==1,index*w,-9999).astype("float32")
            write(source/f"modelos/MC06_{criterion}_aporte.tif",contribution,tr,-9999)
    reports=project/"reports/03A_multicriterio/control_sintetico"
    save_json(reports/"configuracion.json",dict(grid_id="control_sintetico",pesos=weights,cortes=[.2,.4,.6,.8]))
    save_json(reports/"control_calidad.json",dict(grid_id="control_sintetico",run_id="control_sintetico"))
    return source,tr,roi


def execute(name,project,*,only_ids=None,cover_flag=None,models=None):
    nb=json.loads((ROOT/"notebooks"/name).read_text());ns={"RAIZ_PROYECTO": Path(project).resolve()}
    for c in nb["cells"]:
        # La conexión se verifica por separado, con montajes simulados. El control
        # numérico utiliza un proyecto explícito y no interactúa con almacenamiento.
        if c["cell_type"]!="code" or c["id"]=="entorno-inicial" or (only_ids is not None and c["id"] not in only_ids):continue
        source="".join(c["source"])
        source=source.replace("PROYECTO = None",f"PROYECTO = {str(project)!r}")
        source=source.replace("PROYECTO_USOS = None",f"PROYECTO_USOS = {str(project)!r}")
        if cover_flag is not None:source=source.replace("USAR_COBERTURAS = True",f"USAR_COBERTURAS = {cover_flag!r}")
        if models is not None:source=source.replace("MODELOS = ('A','B')",f"MODELOS = {models!r}")
        exec(compile(source,name+"/"+c["id"],"exec"),ns)
    return ns


def hashes(folder):return {str(p.relative_to(folder)):sha256(p) for p in folder.rglob("*.tif")}


def attach_cover(project,tr):
    yy,xx=np.indices((96,96))
    a=((yy//8+xx//8)%5+1).astype("uint8")
    a[32:36,64:68]=99;a[55:59,52:56]=255
    write(project/"source_cover.tif",a,tr,255)
    rows=[]
    for code,label,group,status in [(1,"Bosque",1,1),(2,"Cultivos anuales",3,0),(3,"Café",4,0),(4,"Pasturas",5,0),(5,"Matorral",7,3)]:
        rows.append(dict(code=code,label=label,group=group,forest_status=status,note="",color="#888888"))
    pd.DataFrame(rows).to_csv(project/"source_legend.csv",index=False)
    folder=project/"processed/coberturas/control"
    result=prepare_cover(project/"source_cover.tif",project/"source_legend.csv",project/"grid/roi_mask.tif",
                         project/"grid/context_mask.tif",folder,dataset_id="control",year=2024)
    save_json(project/"config/land_cover_selection.json",dict(output_dir="processed/coberturas/control",signature=result["signature"],
              selection={"dataset_id":"control","name":"Cobertura sintética para verificar el software"}))


def main():
    images=ROOT/"outputs/verificacion_integracion_coberturas";images.mkdir(parents=True,exist_ok=True)
    registry=json.loads((ROOT/"config/notebooks.json").read_text())["notebooks"]
    protected={r["file"]:sha256(ROOT/r["file"]) for r in registry}
    new02=json.loads((ROOT/"notebooks/02A_dinamica_forestal_y_usos.ipynb").read_text())
    expected=json.loads((ROOT/"tests/fixtures/control_sintetico.json").read_text())
    report=dict(date="2026-12-08",scope="Control funcional sintético de software; no piloto territorial ni ejecución en CDSE",
                regression_reference="tests/fixtures/02A_control_sintetico.npz")
    with tempfile.TemporaryDirectory(prefix="flujo_coberturas_") as tmp:
        project=Path(tmp);source,tr,roi=fixture(project);before=hashes(source)
        execute("02A_dinamica_forestal_y_usos.ipynb",project)
        indicators_before=hashes(project/"indicators")
        paths={p.stem:p for p in (project/"indicators").rglob("*.tif")}
        with np.load(ROOT/"tests/fixtures/02A_control_sintetico.npz",allow_pickle=False) as reference:
            assert set(paths)==set(reference.files)
            for key,path in paths.items():
                with rio.open(path) as ds:
                    assert ds.nodata==expected["indicators"][key]["nodata"]
                    actual=ds.read(1);wanted=reference[key]
                    if actual.dtype.kind=="f":np.testing.assert_allclose(actual,wanted,rtol=1e-5,atol=1e-5)
                    else:np.testing.assert_array_equal(actual,wanted)
        report["02A_matches_numerical_reference"]="ok"
        baseline=execute("03B_interpretacion_territorial.ipynb",project)
        assert baseline["cov03"] is None
        for model,rows in expected["sites"].items():
            g=baseline["sitios"][model]
            assert g.sitio.tolist()==[r["sitio"] for r in rows]
            for (_,actual),wanted in zip(g.iterrows(),rows):
                np.testing.assert_allclose([actual.prioritaria_ha,actual.indice_medio],
                                          [wanted["prioritaria_ha"],wanted["indice_medio"]],rtol=0,atol=1e-6)
                assert actual.geometry.equals(geometry_shape(wanted["geometry"]))
        report["03B_matches_candidate_reference"]="ok"
        report["03B_without_cover_full_execution"]="ok"
        attach_cover(project,tr)
        ids={c["id"] for c in new02["cells"] if c["id"].startswith("uc02-")}
        characterized=execute("02A_dinamica_forestal_y_usos.ipynb",project,only_ids=ids)
        assert hashes(project/"indicators")==indicators_before
        report["02A_cover_section_independent"]="ok"
        current=execute("03B_interpretacion_territorial.ipynb",project)
        assert current["cov03_cross"]["metadata"]["area_closure"]=="ok"
        assert hashes(source)==before
        report["03A_input_rasters_unchanged"]="ok"
        for model in ("A","B"):
            a,b=baseline["sitios"][model],current["sitios"][model]
            assert list(a.sitio)==list(b.sitio)
            for col in ["prioritaria_ha","indice_medio"]:
                np.testing.assert_allclose(a[col],b[col],rtol=0,atol=0)
            assert all(x.equals(y) for x,y in zip(a.geometry,b.geometry))
        report["candidate_sites_and_order_unchanged"]="ok"
        groups=current["cov03_cross"]["group_table"]
        with rio.open(source/"modelos/MC05_B_clases.tif") as ds:expected=int((roi&np.isin(ds.read(1),[4,5])).sum())*.09
        assert np.isclose(groups.priority_ha.sum(),expected)
        assert np.isclose(groups.pct_total_priority.sum(),100)
        report["priority_area_closure_and_denominator"]="ok"
        sites_table=pd.read_csv(current["cov03_salida"]/"B_sitios_grupos.csv")
        for site,pct in sites_table.groupby("site").pct_site_priority.sum().items():assert np.isclose(pct,100)
        assert current["cov03_sites"],"El control no generó fichas B"
        report["site_composition"]="ok"
        html=(current["out"]/"B/05_explorador.html").read_text()
        assert "Usos en prioridad B" in html
        report["optional_html_layer"]="ok"
        setup_ids={"d0569c6a","e39cfbc8"}
        disabled=execute("03B_interpretacion_territorial.ipynb",project,only_ids=setup_ids,cover_flag=False)
        assert disabled["cov03"] is None
        only_a=execute("03B_interpretacion_territorial.ipynb",project,only_ids=setup_ids,models=("A",))
        assert only_a["cov03"] is None
        report["explicit_opt_out_and_A_only"]="ok"
        for src,name in [(current["cov03_salida"]/"B_prioridad_por_uso.png","B_usos_sinteticos.png"),
                         (characterized["uc02_salida"]/"UC01_mapa_grupos.png","UC01_sintetico.png")]:shutil.copy2(src,images/name)
        ficha=next((current["out"]/"B").glob("04_ficha_B-*.png"))
        shutil.copy2(ficha,images/"B_ficha_sintetica.png")
        report["synthetic_priority_ha"]=expected
    assert protected=={name:sha256(ROOT/name) for name in protected}
    report["notebook_sources_unchanged"]="ok"
    save_json(ROOT/"docs/verificacion/verificacion_flujo_coberturas.json",report)
    print("Flujo verificado:",ROOT/"docs/verificacion/verificacion_flujo_coberturas.json")


if __name__=="__main__":
    warnings.filterwarnings("ignore",message="FigureCanvasAgg is non-interactive")
    main()
