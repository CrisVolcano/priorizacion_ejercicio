"""Adquisición preparatoria de ESA WorldCover 2021 v200 desde S3 público.

No se utiliza durante el taller si ya está disponible el recorte empaquetado.
"""
from contextlib import ExitStack
from pathlib import Path
import hashlib
import json
import math

import geopandas as gpd
import rasterio as rio
from rasterio.merge import merge
import requests

from coberturas import save_json,sha256

BASE="https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map"
ATTRIBUTION="© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium"


def tile_ids(bounds):
    west,south,east,north=map(float,bounds)
    if not (-180<=west<east<=180 and -90<=south<north<=90):
        raise ValueError("Extensión geográfica inválida o cruce de antimeridiano")
    ids=[]
    for y in range(3*math.floor(south/3),3*math.ceil(north/3),3):
        for x in range(3*math.floor(west/3),3*math.ceil(east/3),3):
            ids.append(f"{'N' if y>=0 else 'S'}{abs(y):02d}{'E' if x>=0 else 'W'}{abs(x):03d}")
    if not ids or len(ids)>16:
        raise ValueError("Extensión demasiado grande para la preparación del taller")
    return ids


def validate_tile(path,tile):
    with rio.open(path) as ds:
        if (ds.count,ds.width,ds.height,ds.dtypes[0],ds.nodata)!=(1,36000,36000,"uint8",0):
            raise ValueError("Archivo incompatible con una tesela WorldCover 2021 v200")
        if ds.crs!=rio.crs.CRS.from_epsg(4326):raise ValueError("CRS de WorldCover inesperado")
        y=int(tile[1:3])*(1 if tile[0]=="N" else -1)
        x=int(tile[4:7])*(1 if tile[3]=="E" else -1)
        expected=(x,y,x+3,y+3)
        if max(abs(a-b) for a,b in zip(ds.bounds,expected))>1e-7:
            raise ValueError("La extensión no corresponde al identificador de tesela")


def download_tile(tile,cache_dir):
    cache_dir=Path(cache_dir);cache_dir.mkdir(parents=True,exist_ok=True)
    name=f"ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
    path=cache_dir/name;metadata=path.with_suffix(".json");url=f"{BASE}/{name}"
    if path.exists() and metadata.exists():
        info=json.loads(metadata.read_text())
        if info.get("url")==url and info.get("sha256")==sha256(path):
            validate_tile(path,tile)
            return path,info
    temporary=path.with_suffix(".part")
    try:
        print("WorldCover: descargando",tile,flush=True)
        with requests.get(url,stream=True,timeout=(15,120)) as response:
            response.raise_for_status();total=0
            with temporary.open("wb") as f:
                for chunk in response.iter_content(1024*1024):
                    if chunk:
                        total+=len(chunk)
                        if total>2_000_000_000:raise ValueError("Descarga fuera del tamaño esperado")
                        f.write(chunk)
            expected=response.headers.get("Content-Length")
            if expected is not None and total!=int(expected):raise ValueError("Descarga incompleta")
            info=dict(url=url,tile=tile,year=2021,version="v200",bytes=total,
                      etag=response.headers.get("ETag"),last_modified=response.headers.get("Last-Modified"),
                      attribution=ATTRIBUTION,license="CC BY 4.0",doi="10.5281/zenodo.7254221")
        validate_tile(temporary,tile)
        temporary.replace(path);info["sha256"]=sha256(path);save_json(metadata,info)
    finally:
        temporary.unlink(missing_ok=True)
    return path,info


def acquire_worldcover(roi_path,cache_dir,buffer_m=5000,margin_m=90):
    g=gpd.read_file(roi_path)
    if g.crs is None or g.empty:raise ValueError("ROI vacío o sin CRS")
    g=g[~g.geometry.is_empty & g.geometry.notna()].copy()
    g=g.to_crs(g.estimate_utm_crs());g.geometry=g.geometry.buffer(buffer_m+margin_m)
    bounds=tuple(g.to_crs(4326).total_bounds)
    paths=[];records=[]
    for tile in tile_ids(bounds):
        path,record=download_tile(tile,cache_dir);paths.append(path);records.append(record)
    info=dict(provider="ESA WorldCover consortium",year=2021,version="v200",bounds_wgs84=bounds,
              tiles=records,attribution=ATTRIBUTION,license="CC BY 4.0",doi="10.5281/zenodo.7254221")
    if len(paths)==1:return paths[0],info
    # Leer solo la ventana necesaria al mosaicar; nunca materializar el mapa global.
    key=hashlib.sha256(json.dumps([bounds,[r["sha256"] for r in records]],sort_keys=True).encode()).hexdigest()[:12]
    mosaic=Path(cache_dir)/f"worldcover_2021_v200_{key}.tif"
    if not mosaic.exists():
        with ExitStack() as stack:
            sources=[stack.enter_context(rio.open(p)) for p in paths]
            array,tr=merge(sources,bounds=bounds,nodata=0,dtype="uint8",method="first")
            profile=sources[0].profile.copy()
            profile.update(height=array.shape[1],width=array.shape[2],transform=tr,compress="deflate",tiled=True,nodata=0)
            with rio.open(mosaic,"w",**profile) as dst:dst.write(array)
    return mosaic,info
