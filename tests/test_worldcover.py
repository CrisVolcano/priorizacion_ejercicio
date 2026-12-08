"""Semántica global, asociación territorial y uso sin red de una caché válida."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
import rasterio as rio
from rasterio.transform import from_origin

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from coberturas import covers_for_roi,read_legend,prepare_cover,sha256
from worldcover import tile_ids,download_tile,BASE


class WorldCoverTests(unittest.TestCase):
    def test_tiles_respect_boundaries_and_hemispheres(self):
        self.assertEqual(tile_ids((-83.3,9.3,-82.8,9.8)),["N09W084"])
        self.assertEqual(tile_ids((-84,9,-81,12)),["N09W084"])
        self.assertEqual(tile_ids((-84.1,8.9,-83.9,9.1)),["N06W087","N06W084","N09W087","N09W084"])
        self.assertEqual(tile_ids((1,-2,2,-1)),["S03E000"])
        with self.assertRaises(ValueError):tile_ids((179,9,-179,12))

    def test_global_semantics_remain_distinct(self):
        legend=read_legend(ROOT/"config/coberturas/worldcover_2021_v200.csv").set_index("code")
        self.assertEqual(set(legend.index),{10,20,30,40,50,60,70,80,90,95,100})
        self.assertEqual(legend.loc[10,"group"],18)
        self.assertEqual(legend.loc[10,"forest_status"],3)
        self.assertEqual(legend.loc[30,"group"],8)
        self.assertNotEqual(legend.loc[30,"group"],5)
        self.assertEqual(legend.loc[40,"group"],19)
        self.assertNotEqual(legend.loc[40,"group"],3)

    def test_catalog_only_offers_available_crops_of_exact_roi(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ["cr.tif","pan.tif","legend.csv"]:(root/name).write_text("presente")
            rows=[dict(dataset_id="global",name="Global CR",roi_id="cr",path="cr.tif",legend="legend.csv",year=2021,status="preparado"),
                  dict(dataset_id="nacional",name="Panamá",roi_id="pan",path="pan.tif",legend="legend.csv",year=2021,status="preparado")]
            pd.DataFrame(rows).to_csv(root/"catalog.csv",index=False)
            self.assertEqual(covers_for_roi(root,root/"catalog.csv","cr").dataset_id.tolist(),["global"])
            self.assertEqual(covers_for_roi(root,root/"catalog.csv","pan").dataset_id.tolist(),["nacional"])
            empty=covers_for_roi(root,root/"catalog.csv","otro")
            self.assertTrue(empty.empty);self.assertIn("dataset_id",empty)
            (root/"cr.tif").unlink()
            self.assertTrue(covers_for_roi(root,root/"catalog.csv","cr").empty)

    def test_all_global_classes_and_nodata_survive_common_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);tr=from_origin(500000,1700000,30,30)
            source=np.array([[10,20,30,40],[50,60,70,80],[90,95,100,0],[10,30,40,0]],dtype="uint8")
            def write(name,a,nd):
                with rio.open(root/name,"w",driver="GTiff",height=4,width=4,count=1,dtype="uint8",crs=32616,transform=tr,nodata=nd) as ds:ds.write(a,1)
            write("src.tif",source,0);write("roi.tif",np.ones((4,4),dtype="uint8"),255)
            legend=ROOT/"config/coberturas/worldcover_2021_v200.csv"
            result=prepare_cover(root/"src.tif",legend,root/"roi.tif",root/"roi.tif",root/"out",dataset_id="worldcover",year=2021)
            self.assertEqual(result["unmapped_codes"],[])
            with rio.open(root/"out/land_use_groups.tif") as ds:
                a=ds.read(1);self.assertEqual(a[0,0],18);self.assertEqual(a[0,2],8);self.assertEqual(a[0,3],19);self.assertEqual(a[2,3],255)
            with rio.open(root/"out/forest_context_2021.tif") as ds:self.assertEqual(ds.read(1)[0,0],3)
            table=pd.read_csv(root/"out/areas_groups.csv")
            self.assertAlmostEqual(table.area_ha.sum(),16*.09);self.assertAlmostEqual(table.pct_roi.sum(),100)
            write("src.tif",np.zeros((4,4),dtype="uint8"),0)
            with self.assertRaisesRegex(ValueError,"no tiene información válida"):
                prepare_cover(root/"src.tif",legend,root/"roi.tif",root/"roi.tif",root/"empty",dataset_id="worldcover",year=2021)
            write("src.tif",np.full((4,4),99,dtype="uint8"),0)
            with self.assertRaisesRegex(ValueError,"ninguna celda"):
                prepare_cover(root/"src.tif",legend,root/"roi.tif",root/"roi.tif",root/"unknown",dataset_id="worldcover",year=2021)

    def test_valid_cache_does_not_call_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);name="ESA_WorldCover_10m_2021_v200_N09W084_Map.tif";path=root/name
            # TIFF disperso de prueba: valida estructura, no representa una descarga real.
            with rio.open(path,"w",driver="GTiff",height=36000,width=36000,count=1,dtype="uint8",crs=4326,
                          transform=from_origin(-84,12,3/36000,3/36000),nodata=0,tiled=True,SPARSE_OK="TRUE"):pass
            info=dict(url=f"{BASE}/{name}",sha256=sha256(path))
            path.with_suffix(".json").write_text(json.dumps(info))
            with patch("worldcover.requests.get",side_effect=AssertionError("No debe utilizar red")):
                actual,_=download_tile("N09W084",root)
            self.assertEqual(actual,path)


if __name__=="__main__":unittest.main()
