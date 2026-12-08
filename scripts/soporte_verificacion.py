"""Workspace temporal a partir de un ROI; apoyo de comprobaciones locales sin red."""
from pathlib import Path
import shutil

import rasterio as rio
import yaml

from coberturas import make_preparation_grid


def project_from_roi(root,source,project):
    root,project=Path(root),Path(project)
    for name in ["config","roi","grid"]:(project/name).mkdir(parents=True,exist_ok=True)
    make_preparation_grid(root/source["roi_path"],project/"grid")
    shutil.copy2(project/"grid/roi.gpkg",project/"roi/roi_validado.gpkg")
    with rio.open(project/"grid/roi_mask.tif") as ds:
        grid=dict(height=ds.height,width=ds.width,transform=list(ds.transform)[:6],crs_wkt=ds.crs.to_wkt())
    cfg=dict(roi_id=source["roi_id"],country_code=source["country_codes"][0],grid_id="verificacion_temporal",grid=grid)
    (project/"config/project_config.yaml").write_text(yaml.safe_dump(cfg))
    return cfg
