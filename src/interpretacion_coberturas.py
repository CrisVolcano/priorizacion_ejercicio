"""Lectura opcional de 01, caracterización y cruce descriptivo de prioridades.

No descarga fuentes ni modifica índices, clases, máscaras o sitios de 03A.
"""
from __future__ import annotations

from contextlib import ExitStack
from pathlib import Path
import json
import math

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio as rio
from rasterio.features import rasterize
from rasterio.windows import Window, from_bounds

from coberturas import GROUPS, FOREST, NODATA, _profile, _read_masks, read_legend, save_json, sha256, plot_cover

MISSING_PRIORITY = 254  # Prioridad existente, sin dato temático; 255 queda fuera de prioridad.
MISSING_LABEL = "Prioridad sin información de cobertura"


def _windows(shape, size=1024):
    for row in range(0, shape[0], size):
        for col in range(0, shape[1], size):
            yield Window(col, row, min(size, shape[1]-col), min(size, shape[0]-row))


def _same_grid(ds, cover):
    if (ds.crs, ds.transform, ds.shape) != (cover["crs"], cover["transform"], cover["shape"]):
        raise ValueError(f"Capa desalineada con la selección de 01: {ds.name}")


def load_selected_cover(project):
    """None si nunca se seleccionó capa; una selección declarada inválida produce error claro."""
    project = Path(project).expanduser().resolve()
    selection_path = project/"config/land_cover_selection.json"
    if not selection_path.exists():
        return None
    selection = json.loads(selection_path.read_text())
    relative = Path(selection["output_dir"])
    folder = (project/relative).resolve()
    if relative.is_absolute() or not folder.is_relative_to(project):
        raise ValueError("La selección de coberturas debe apuntar a productos dentro del proyecto")
    manifest = json.loads((folder/"manifest.json").read_text())
    if manifest["signature"] != selection["signature"]:
        raise ValueError("La selección y sus productos no coinciden; repita solo el bloque de coberturas de 01")
    required = {"land_cover_source.tif", "land_use_groups.tif", "legend.csv", f"forest_context_{manifest['year']}.tif"}
    hashes = manifest.get("file_hashes", {})
    if not required <= set(hashes):
        raise ValueError("Manifiesto de coberturas incompleto")
    for name, expected in hashes.items():
        p = (folder/name).resolve()
        if not p.is_relative_to(folder) or not p.is_file() or sha256(p) != expected:
            raise ValueError(f"Producto de coberturas ausente o modificado: {name}. Repita su bloque en 01.")
    roi_path, ctx_path = project/"grid/roi_mask.tif", project/"grid/context_mask.tif"
    for name, p in (("roi_sha256", roi_path), ("context_sha256", ctx_path)):
        if sha256(p) != manifest[name]:
            raise ValueError("Las máscaras cambiaron después de preparar coberturas; repetir su bloque de 01")
    _, _, (crs, transform, shape) = _read_masks(roi_path, ctx_path)
    grid = manifest["grid"]
    if str(crs) != grid["crs"] or tuple(transform)[:6] != tuple(grid["transform"]) or shape != tuple(grid["shape"]):
        raise ValueError("La selección de coberturas pertenece a otra grilla")
    cover = dict(project=project, folder=folder, manifest=manifest, signature=manifest["signature"],
                 dataset_id=manifest["dataset_id"], year=manifest["year"], crs=crs,
                 transform=transform, shape=shape, roi_mask=roi_path, context_mask=ctx_path,
                 legend=read_legend(folder/"legend.csv"),
                 name=selection.get("selection",{}).get("name") or manifest["dataset_id"])
    for name in required - {"legend.csv"}:
        with rio.open(folder/name) as ds:
            _same_grid(ds, cover)
            if ds.tags().get("signature") != cover["signature"]:
                raise ValueError(f"Firma incompatible en {name}")
    return cover


def characterize_cover(cover, output_dir):
    """UC01: áreas y mapa. UC02: contraste descriptivo de referencias, si existe bosque 2020."""
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir/"control_calidad.json").unlink(missing_ok=True)
    for source, target in (("areas_source.csv","UC01_clases.csv"),
                           ("areas_groups.csv","UC01_grupos.csv"),
                           ("areas_forest_context.csv","UC01_contexto_forestal.csv")):
        pd.read_csv(cover["folder"]/source).to_csv(output_dir/target, index=False)
    forest = cover["project"]/"processed/forest_2020.tif"
    comparison = "sin_bosque_2020"
    if forest.exists():
        counts = np.zeros(3*256, dtype="int64")
        with rio.open(forest) as f, rio.open(cover["roi_mask"]) as r, rio.open(cover["folder"]/f"forest_context_{cover['year']}.tif") as t:
            _same_grid(f, cover)
            for w in _windows(cover["shape"]):
                mask = r.read(1, window=w)==1
                a = f.read(1, window=w); b = t.read(1, window=w)
                if not np.isin(a[mask],[0,1,255]).all():
                    raise ValueError("Bosque de referencia 2020 debe usar códigos 0, 1, 255")
                ref = np.where(a==255,2,a).astype("int32")
                counts += np.bincount((ref[mask]*256+b[mask]).astype(int), minlength=len(counts))
        ha = abs(cover["transform"].a*cover["transform"].e)/10000
        rows = []
        for code in np.flatnonzero(counts):
            ref, status = divmod(int(code),256)
            rows.append(dict(bosque_2020={0:"No bosque",1:"Bosque",2:"Sin información"}[ref],
                             contexto_forestal_codigo=status,contexto_forestal=FOREST[status],
                             cells=int(counts[code]),area_ha=counts[code]*ha,
                             pct_roi=100*counts[code]/counts.sum()))
        pd.DataFrame(rows).to_csv(output_dir/"UC02_referencias_forestales.csv",index=False)
        comparison = "generado; diferencias de fuente/fecha, no cambio forestal validado"
    metadata = dict(dataset_id=cover["dataset_id"],year=cover["year"],signature=cover["signature"],
                    coverage=cover["manifest"]["coverage"],forest_comparison=comparison,
                    role="caracterizacion; no modifica indicadores ni A/B")
    fig = plot_cover(cover["folder"],cover["project"]/"roi/roi_validado.gpkg",
                     output_dir/"UC01_mapa_grupos.png",context_mask_path=cover["context_mask"],title=cover["name"])
    save_json(output_dir/"control_calidad.json",metadata)
    return metadata, fig


def _table(counts, labels, ha, total_high):
    """Filas [ROI, evaluado, excluido, indeterminado, prioridad]; todos los denominadores explícitos."""
    rows = []
    for code in np.flatnonzero(counts[0]):
        total, evaluated, excluded, unknown, high = map(int,counts[:,code])
        rows.append(dict(code=int(code),label=labels.get(int(code),f"Clase {code} sin correspondencia"),
                         roi_ha=total*ha,evaluated_ha=evaluated*ha,excluded_ha=excluded*ha,
                         indeterminate_ha=unknown*ha,priority_ha=high*ha,
                         pct_total_priority=100*high/total_high if total_high else np.nan,
                         pct_priority_within_use_roi=100*high/total))
    return pd.DataFrame(rows)


def cross_priority_by_cover(cover, classes_path, state_path, output_dir, index_path=None):
    """Cruce por bloques a resolución original. Ningún píxel prioritario se elimina por NoData temático."""
    output_dir = Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/"control_calidad.json").unlink(missing_ok=True)
    inputs = [Path(classes_path),Path(state_path)] + ([Path(index_path)] if index_path else [])
    before = {p.name:sha256(p) for p in inputs}
    if index_path:
        with rio.open(index_path) as ds:_same_grid(ds,cover)
    source_counts = np.zeros((5,NODATA+1),dtype="int64")
    group_counts = np.zeros((5,256),dtype="int64")
    map_path = output_dir/"B_prioridad_por_uso.tif"
    temp = map_path.with_suffix(".tmp.tif")
    try:
        with ExitStack() as stack:
            r = stack.enter_context(rio.open(cover["roi_mask"]))
            c = stack.enter_context(rio.open(classes_path)); e = stack.enter_context(rio.open(state_path))
            a = stack.enter_context(rio.open(cover["folder"]/"land_cover_source.tif"))
            g = stack.enter_context(rio.open(cover["folder"]/"land_use_groups.tif"))
            for ds in (c,e,a,g): _same_grid(ds,cover)
            dst = stack.enter_context(rio.open(temp,"w",**_profile(cover["crs"],cover["transform"],cover["shape"],"uint8",255)))
            for w in _windows(cover["shape"]):
                roi = r.read(1,window=w)==1
                cls, state = c.read(1,window=w), e.read(1,window=w)
                original, groups = a.read(1,window=w), g.read(1,window=w)
                if not np.isin(state[roi],[0,1,2]).all():
                    raise ValueError("Estados B inválidos dentro del ROI")
                if not np.array_equal((state==1)&roi,np.isin(cls,[1,2,3,4,5])&roi):
                    raise ValueError("Clases B y máscara efectiva no concuerdan")
                high = roi & (state==1) & np.isin(cls,[4,5])
                masks = [roi,roi&(state==1),roi&(state==0),roi&(state==2),high]
                for i,m in enumerate(masks):
                    source_counts[i] += np.bincount(original[m].astype(int),minlength=NODATA+1)
                    group_counts[i] += np.bincount(groups[m].astype(int),minlength=256)
                image = np.full(cls.shape,255,dtype="uint8")
                image[high] = groups[high]
                image[high & (groups==255)] = MISSING_PRIORITY
                dst.write(image,1,window=w)
            dst.update_tags(coverage_signature=cover["signature"],dataset_id=cover["dataset_id"],
                            year=str(cover["year"]),role="cruce descriptivo B; no es otro indice",
                            code_254=MISSING_LABEL,code_255="Fuera de prioridad alta/muy alta")
        temp.replace(map_path)
    finally:
        temp.unlink(missing_ok=True)
    totals = source_counts.sum(axis=1)
    if not np.array_equal(totals,group_counts.sum(axis=1)) or totals[0] != totals[1:4].sum():
        raise ValueError("El cruce no conserva las superficies de B")
    high = int(totals[4]); ha = abs(cover["transform"].a*cover["transform"].e)/10000
    labels = dict(zip(cover["legend"].code,cover["legend"].label));labels[NODATA]="Sin información de la fuente"
    source_table = _table(source_counts,labels,ha,high)
    group_table = _table(group_counts,{k:v[0] for k,v in GROUPS.items()},ha,high)
    source_table.to_csv(output_dir/"B_prioridad_por_clase.csv",index=False)
    group_table.to_csv(output_dir/"B_prioridad_por_grupo.csv",index=False)
    after = {p.name:sha256(p) for p in inputs}
    if before != after:
        raise ValueError("Un archivo de 03A cambió durante la lectura; repetir con entradas estables")
    metadata = dict(dataset_id=cover["dataset_id"],year=cover["year"],coverage_signature=cover["signature"],
                    total_roi_cells=int(totals[0]),evaluated_cells=int(totals[1]),priority_cells=high,
                    priority_ha=high*ha,priority_without_coverage_ha=int(group_counts[4,255])*ha,
                    priority_unmapped_class_ha=int(group_counts[4,0])*ha,
                    area_closure="ok",source_03A_unchanged=True,input_hashes=before,
                    denominators=dict(pct_total_priority="Toda la prioridad alta/muy alta B, incluyendo sin información",
                                      pct_priority_within_use_roi="Toda la superficie de ese uso en el ROI, no solo la evaluada"),
                    map_codes={"254":MISSING_LABEL,"255":"Fuera de prioridad alta/muy alta"})
    save_json(output_dir/"control_calidad.json",metadata)
    return dict(folder=output_dir,map_path=map_path,source_table=source_table,group_table=group_table,metadata=metadata)


def summarize_sites_by_cover(cover, classes_path, sites, output_dir):
    """La composición de cada ficha se refiere solo a sus píxeles prioritarios."""
    output_dir = Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    result = sites.copy(); source_rows=[]; group_rows=[]; summaries={}
    ha=abs(cover["transform"].a*cover["transform"].e)/10000
    labels=dict(zip(cover["legend"].code,cover["legend"].label));labels[NODATA]="Sin información de la fuente"
    with rio.open(classes_path) as c, rio.open(cover["folder"]/"land_cover_source.tif") as a, rio.open(cover["folder"]/"land_use_groups.tif") as g, rio.open(cover["roi_mask"]) as r:
        for ds in (c,a,g,r):_same_grid(ds,cover)
        if sites.crs != cover["crs"]:raise ValueError("Sitios con CRS distinto al de la prioridad")
        for idx,row in result.iterrows():
            wf=from_bounds(*row.geometry.bounds,transform=cover["transform"])
            x0=max(0,math.floor(wf.col_off));y0=max(0,math.floor(wf.row_off))
            x1=min(c.width,math.ceil(wf.col_off+wf.width));y1=min(c.height,math.ceil(wf.row_off+wf.height))
            if x1<=x0 or y1<=y0:continue
            w=Window(x0,y0,x1-x0,y1-y0);cls=c.read(1,window=w)
            mask=rasterize([(row.geometry,1)],out_shape=cls.shape,transform=c.window_transform(w),fill=0,dtype="uint8")==1
            mask &= (r.read(1,window=w)==1)&np.isin(cls,[4,5])
            n=int(mask.sum());site=str(row["sitio"])
            if not n:continue
            for arr,names,rows in ((a.read(1,window=w),labels,source_rows),
                                   (g.read(1,window=w),{k:v[0] for k,v in GROUPS.items()},group_rows)):
                values,counts=np.unique(arr[mask],return_counts=True)
                for code,count in zip(values,counts):
                    rows.append(dict(site=site,code=int(code),label=names.get(int(code),f"Clase {code} sin correspondencia"),
                                     priority_ha=int(count)*ha,pct_site_priority=100*int(count)/n))
            observed=[v for v in group_rows if v["site"]==site]
            top=sorted(observed,key=lambda v:(-v["priority_ha"],v["code"]))[0]
            missing=sum(v["priority_ha"] for v in observed if v["code"] in [0,255])
            summaries[site]=dict(label=top["label"],pct=top["pct_site_priority"],missing_ha=missing,priority_ha=n*ha)
            result.loc[idx,"uso_prioritario"]=top["label"]
            result.loc[idx,"uso_prioritario_pct"]=top["pct_site_priority"]
            result.loc[idx,"uso_sin_info_ha"]=missing
    cols=["site","code","label","priority_ha","pct_site_priority"]
    pd.DataFrame(source_rows,columns=cols).to_csv(output_dir/"B_sitios_clases.csv",index=False)
    pd.DataFrame(group_rows,columns=cols).to_csv(output_dir/"B_sitios_grupos.csv",index=False)
    if not result.empty:
        dest=output_dir/"B_sitios_contexto_uso.gpkg";dest.unlink(missing_ok=True)
        result.to_file(dest,layer="sitios",index=False)
    return result,summaries


def plot_priority_uses(cover,cross,roi_path,destination):
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap,BoundaryNorm
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FuncFormatter
    from rasterio.enums import Resampling
    from rasterio.plot import plotting_extent
    with rio.open(cross["map_path"]) as ds, rio.open(cover["roi_mask"]) as mask:
        scale=max(1,math.ceil(max(ds.shape)/1400));shape=(math.ceil(ds.height/scale),math.ceil(ds.width/scale))
        a=ds.read(1,out_shape=shape,resampling=Resampling.nearest);roi=mask.read(1,out_shape=shape,resampling=Resampling.nearest)==1
        ext=plotting_extent(ds)
    table=cross["group_table"];codes=table.loc[table.priority_ha>0,"code"].astype(int).tolist()
    codes=[MISSING_PRIORITY if x==255 else x for x in codes]
    colors={**{k:v[1] for k,v in GROUPS.items()},MISSING_PRIORITY:"#777777"}
    labels={**{k:v[0] for k,v in GROUPS.items()},MISSING_PRIORITY:MISSING_LABEL}
    preview=np.zeros(a.shape,dtype="uint8")
    for i,code in enumerate(codes,1):preview[a==code]=i
    preview=np.ma.masked_where(~roi,preview)
    fig,ax=plt.subplots(figsize=(11,8))
    ax.imshow(preview,extent=ext,cmap=ListedColormap(["#f0f0ed"]+[colors[c] for c in codes]),
              norm=BoundaryNorm(np.arange(len(codes)+2)-.5,len(codes)+1),interpolation="nearest")
    roi_geo=gpd.read_file(roi_path).to_crs(cover["crs"])
    roi_geo.boundary.plot(ax=ax,color="#333333",linewidth=.65)
    xmin,ymin,xmax,ymax=roi_geo.total_bounds;pad=.04*max(xmax-xmin,ymax-ymin)
    ax.set_xlim(xmin-pad,xmax+pad);ax.set_ylim(ymin-pad,ymax+pad)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v/1000:g}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v/1000:g}"))
    handles=[Patch(facecolor=colors[c],label=labels[c]) for c in codes]
    handles += [Patch(facecolor="#f0f0ed",label="Otra superficie del ROI"),Line2D([0],[0],color="#333333",label="Límite ROI")]
    ax.legend(handles=handles,loc="upper left",bbox_to_anchor=(1.01,1),fontsize=8)
    ax.set(title=f"Usos en prioridad alta/muy alta B · cobertura {cover['year']}",aspect="equal",xlabel="Este (km)",ylabel="Norte (km)")
    fig.text(.5,.02,"Cruce descriptivo: conserva el índice B y su bosque de referencia 2020.",ha="center",fontsize=9)
    fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(destination,dpi=150,bbox_inches="tight")
    return fig


def add_folium_uses(map_object,cover,cross,max_side=1200):
    """Capa opcional; se mantienen los GeoTIFF a resolución original."""
    import folium
    from html import escape
    from matplotlib.colors import to_rgba
    from rasterio.transform import from_bounds as grid_from_bounds
    from rasterio.warp import transform_bounds,reproject,Resampling
    with rio.open(cross["map_path"]) as ds:
        wb=transform_bounds(ds.crs,"EPSG:3857",*ds.bounds,densify_pts=21)
        scale=max_side/max(wb[2]-wb[0],wb[3]-wb[1])
        width=max(1,round((wb[2]-wb[0])*scale));height=max(1,round((wb[3]-wb[1])*scale))
        dest=np.full((height,width),255,dtype="uint8")
        reproject(rio.band(ds,1),dest,src_transform=ds.transform,src_crs=ds.crs,src_nodata=255,
                  dst_transform=grid_from_bounds(*wb,width,height),dst_crs="EPSG:3857",dst_nodata=255,resampling=Resampling.nearest)
    rgba=np.zeros((height,width,4),dtype="uint8")
    colors={**{k:v[1] for k,v in GROUPS.items() if k!=255},MISSING_PRIORITY:"#777777"}
    names={**{k:v[0] for k,v in GROUPS.items()},MISSING_PRIORITY:MISSING_LABEL}
    for code,color in colors.items():rgba[dest==code]=np.array(to_rgba(color))*255
    ll=transform_bounds("EPSG:3857","EPSG:4326",*wb);bounds=[[ll[1],ll[0]],[ll[3],ll[2]]]
    folium.raster_layers.ImageOverlay(rgba,bounds=bounds,name=f"Usos en prioridad B · {cover['year']}",opacity=.9,show=False).add_to(map_object)
    present=cross["group_table"].loc[cross["group_table"].priority_ha>0,"code"].astype(int).tolist()
    present=[MISSING_PRIORITY if c==255 else c for c in present]
    legend='<div style="position:fixed;bottom:35px;right:12px;z-index:9999;background:white;padding:9px;max-width:310px;max-height:230px;overflow:auto;font-size:11px"><b>Usos en prioridad B — al activar esa capa</b><br>'
    legend+=''.join(f'<span style="color:{colors[c]}">■</span> {escape(names[c])}<br>' for c in present)
    map_object.get_root().html.add_child(folium.Element(legend+'</div>'))
