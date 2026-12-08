"""Controles del cruce: conservar prioridad, distinguir desconocidos y usar denominadores correctos."""
from pathlib import Path
import sys
import tempfile
import unittest

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio as rio
from rasterio.transform import from_origin
from shapely.geometry import box

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from coberturas import prepare_cover,save_json,sha256
from interpretacion_coberturas import (load_selected_cover,cross_priority_by_cover,
                                      summarize_sites_by_cover)


class InterpretationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.p=Path(self.temp.name)
        for d in ["grid","config","processed"]:(self.p/d).mkdir()
        self.tr=from_origin(500000,1700000,30,30)
        self.roi=np.ones((4,4),dtype="uint8");self.roi[-1]=0
        self.write("grid/roi_mask.tif",self.roi,255)
        self.write("grid/context_mask.tif",np.ones((4,4),dtype="uint8"),255)
        self.source=np.array([[2,2,99,255],[1,2,2,1],[2,1,1,2],[1,1,1,1]],dtype="uint8")
        self.write("source.tif",self.source,255)
        pd.DataFrame([dict(code=1,label="Bosque",group=1,forest_status=1,note="",color="#008800"),
                      dict(code=2,label="Cultivo",group=3,forest_status=0,note="",color="#ffbb00")]).to_csv(self.p/"legend.csv",index=False)
        out=self.p/"processed/coberturas/test"
        m=prepare_cover(self.p/"source.tif",self.p/"legend.csv",self.p/"grid/roi_mask.tif",
                        self.p/"grid/context_mask.tif",out,dataset_id="test",year=2024)
        save_json(self.p/"config/land_cover_selection.json",dict(output_dir="processed/coberturas/test",signature=m["signature"],selection={"name":"Prueba"}))
        self.cover=load_selected_cover(self.p)
        self.state=np.where(self.roi,1,255).astype("uint8");self.state[1,0]=0;self.state[2,0]=2
        self.classes=np.where(self.state==1,2,255).astype("uint8")
        self.classes[0]=[4,5,4,5];self.classes[1,1]=4
        self.write("classes.tif",self.classes,255);self.write("state.tif",self.state,255)

    def tearDown(self):self.temp.cleanup()

    def write(self,name,a,nodata,tr=None):
        with rio.open(self.p/name,"w",driver="GTiff",height=4,width=4,count=1,dtype=str(a.dtype),
                      crs="EPSG:32616",transform=tr or self.tr,nodata=nodata) as dst:dst.write(a,1)

    def cross(self):
        return cross_priority_by_cover(self.cover,self.p/"classes.tif",self.p/"state.tif",self.p/"report")

    def test_priority_includes_unmapped_and_source_nodata(self):
        before=sha256(self.p/"classes.tif");result=self.cross();table=result["group_table"]
        self.assertAlmostEqual(table.priority_ha.sum(),5*.09)
        self.assertAlmostEqual(table.pct_total_priority.sum(),100)
        self.assertAlmostEqual(result["metadata"]["priority_without_coverage_ha"],.09)
        self.assertAlmostEqual(result["metadata"]["priority_unmapped_class_ha"],.09)
        with rio.open(result["map_path"]) as ds:
            a=ds.read(1);self.assertEqual(a[0,2],0);self.assertEqual(a[0,3],254);self.assertEqual(a[2,1],255)
        self.assertEqual(before,sha256(self.p/"classes.tif"))

    def test_percentages_have_different_denominators(self):
        table=self.cross()["group_table"].set_index("code")
        # Tres píxeles de cultivo prioritarios de cinco prioritarios totales;
        # el ROI tiene seis píxeles de cultivo en total.
        self.assertAlmostEqual(table.loc[3,"pct_total_priority"],60)
        self.assertAlmostEqual(table.loc[3,"pct_priority_within_use_roi"],50)
        self.assertAlmostEqual(table.roi_ha.sum(),12*.09)
        self.assertAlmostEqual(table.evaluated_ha.sum()+table.excluded_ha.sum()+table.indeterminate_ha.sum(),table.roi_ha.sum())

    def test_no_priority_is_not_reported_as_a_percentage(self):
        self.classes[self.classes!=255]=2;self.write("classes.tif",self.classes,255)
        result=self.cross();self.assertTrue(result["group_table"].pct_total_priority.isna().all())
        self.assertEqual(result["metadata"]["priority_cells"],0)

    def test_wrong_grid_and_inconsistent_states_are_rejected(self):
        self.write("state.tif",self.state,255,from_origin(500010,1700000,30,30))
        with self.assertRaisesRegex(ValueError,"desalineada"):self.cross()
        self.state[0,0]=0;self.write("state.tif",self.state,255)
        with self.assertRaisesRegex(ValueError,"no concuerdan"):self.cross()

    def test_sites_describe_only_priority_pixels(self):
        g=gpd.GeoDataFrame({"sitio":["B-01"]},geometry=[box(500000,1699880,500120,1700000)],crs="EPSG:32616")
        result,summary=summarize_sites_by_cover(self.cover,self.p/"classes.tif",g,self.p/"sites")
        self.assertEqual(summary["B-01"]["label"],"Cultivos anuales / ciclo corto")
        self.assertAlmostEqual(summary["B-01"]["pct"],60)
        self.assertAlmostEqual(summary["B-01"]["missing_ha"],.18)
        table=pd.read_csv(self.p/"sites/B_sitios_grupos.csv")
        self.assertAlmostEqual(table.priority_ha.sum(),5*.09)
        self.assertAlmostEqual(table.pct_site_priority.sum(),100)

    def test_no_selection_is_optional_but_tampered_selection_is_not_silent(self):
        other=self.p/"empty";other.mkdir();self.assertIsNone(load_selected_cover(other))
        with rio.open(self.cover["folder"]/"land_use_groups.tif","r+") as ds:ds.write(np.ones((4,4),dtype="uint8"),1)
        with self.assertRaisesRegex(ValueError,"modificado"):load_selected_cover(self.p)


if __name__=="__main__":unittest.main()
