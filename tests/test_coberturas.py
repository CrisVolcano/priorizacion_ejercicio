"""Casos pequeños para errores que alterarían áreas o significados de las clases."""
import json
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from coberturas import prepare_cover


class CoverTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.p = Path(self.temp.name)
        self.tr = from_origin(500000, 1700000, 30, 30)
        self.crs = "EPSG:32616"
        self.write("roi.tif", np.array([[1, 1], [1, 0]], dtype="uint8"), 255)
        self.write("ctx.tif", np.ones((2, 2), dtype="uint8"), 255)
        pd.DataFrame([
            dict(code=1,label="Bosque",group=1,forest_status=1,note="",color="#008800"),
            dict(code=2,label="Cultivo",group=3,forest_status=0,note="",color="#aa8800"),
        ]).to_csv(self.p / "legend.csv", index=False)

    def tearDown(self): self.temp.cleanup()

    def write(self, name, a, nodata, transform=None):
        with rio.open(self.p / name, "w", driver="GTiff", height=a.shape[0], width=a.shape[1],
                      count=1, dtype=str(a.dtype), crs=self.crs, transform=transform or self.tr,
                      nodata=nodata) as dst: dst.write(a, 1)

    def prepare(self, source="src.tif", **kw):
        return prepare_cover(self.p/source, self.p/"legend.csv", self.p/"roi.tif",
                             self.p/"ctx.tif", self.p/"out", dataset_id="test", year=2024, **kw)

    def test_unknown_zero_is_not_nodata_and_areas_close(self):
        self.write("src.tif", np.array([[0, 1], [255, 2]], dtype="uint8"), 255)
        result = self.prepare()
        with rio.open(self.p/"out/land_use_groups.tif") as ds:
            np.testing.assert_array_equal(ds.read(1), [[0,1],[255,3]])
        self.assertEqual(result["unmapped_codes"], [0])
        self.assertAlmostEqual(result["coverage"]["roi"]["coverage_pct"], 200/3)
        table = pd.read_csv(self.p/"out/areas_groups.csv")
        self.assertAlmostEqual(table.area_ha.sum(), .27)
        self.assertAlmostEqual(table.pct_roi.sum(), 100)

    def test_mode_aggregates_codes_and_rejects_continuous_data(self):
        tr = from_origin(500000, 1700000, 10, 10)
        a = np.ones((6,6), dtype="float32")
        a[:3,:3] = 2; a[0,0] = 1
        self.write("src.tif", a, 1e9, tr)
        self.prepare()
        with rio.open(self.p/"out/land_cover_source.tif") as ds:
            self.assertEqual(ds.read(1)[0,0], 2)
        a[0,0] = 1.5; self.write("src.tif", a, 1e9, tr)
        with self.assertRaisesRegex(ValueError, "continua"):
            self.prepare()

    def test_misaligned_masks_rejected(self):
        self.write("src.tif", np.ones((2,2), dtype="uint8"), 255)
        self.write("ctx.tif", np.ones((2,2), dtype="uint8"), 255,
                   from_origin(500010,1700000,30,30))
        with self.assertRaisesRegex(ValueError,"desalineadas"): self.prepare()

    def test_vector_codes_and_overlap_guard(self):
        g = gpd.GeoDataFrame({"class_id":[2]}, geometry=[box(500000,1699940,500060,1700000)], crs=self.crs)
        g.to_file(self.p/"src.gpkg",index=False)
        result = self.prepare("src.gpkg", code_field="class_id")
        self.assertEqual(result["coverage"]["roi"]["coverage_pct"],100)
        overlap = gpd.GeoDataFrame({"class_id":[2,1]}, geometry=[g.geometry[0],g.geometry[0]], crs=self.crs)
        (self.p/"src.gpkg").unlink(); overlap.to_file(self.p/"src.gpkg",index=False)
        with self.assertRaisesRegex(ValueError,"solapados"):
            self.prepare("src.gpkg",code_field="class_id")

    def test_cache_detects_modified_output(self):
        self.write("src.tif", np.ones((2,2), dtype="uint8"), 255)
        original = self.prepare()
        with rio.open(self.p/"out/land_use_groups.tif","r+") as ds:
            ds.write(np.full((2,2),3,dtype="uint8"),1)
        restored = self.prepare()
        self.assertEqual(original["signature"],restored["signature"])
        with rio.open(self.p/"out/land_use_groups.tif") as ds:
            self.assertTrue(np.all(ds.read(1)==1))


if __name__ == "__main__": unittest.main()
