from pathlib import Path
import json
import sys
import tempfile
import unittest
import zipfile

import numpy as np
import rasterio as rio
from rasterio.transform import from_origin
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from recuperacion import REQUIRED, reduce_zip, restore_zip, sha256


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / "original"
        self.project.mkdir()
        transform = from_origin(500000, 1000000, 30, 30)
        cfg = dict(country_code="PAN", roi_id="territorio_propio", grid_id="abc123",
                   grid=dict(crs="EPSG:32617", height=3, width=4, transform=list(transform)[:6]))
        for name in REQUIRED:
            p = self.project / name
            p.parent.mkdir(parents=True, exist_ok=True)
            if p.suffix == ".tif":
                with rio.open(p, "w", driver="GTiff", crs="EPSG:32617", transform=transform,
                              height=3, width=4, count=1, dtype="uint8") as ds:
                    ds.write(np.ones((3, 4), dtype="uint8"), 1)
            else:
                p.write_text("control")
        (self.project / "config/project_config.yaml").write_text(yaml.safe_dump(cfg))
        for name in ["raw/cache.npy", "reports/control.json", "indicators/02A/resultado.csv", "priority/03A/resultado.csv"]:
            p = self.project / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text("resultado")
        self.zip = self.archive("completo.zip", "carpeta/HND/nombre_anterior/otra_grilla")

    def archive(self, name, prefix="", omit=None, extra=None):
        target = self.root / name
        with zipfile.ZipFile(target, "w") as z:
            for p in self.project.rglob("*"):
                if p.is_file() and str(p.relative_to(self.project)) != omit:
                    z.write(p, str(Path(prefix) / p.relative_to(self.project)))
            if extra:
                z.writestr(extra, "dato")
        return target

    def test_reduce_keeps_products_and_results_without_raw(self):
        before = sha256(self.zip)
        reduced = Path(reduce_zip(self.zip)["zip"])
        self.assertEqual(before, sha256(self.zip))
        with zipfile.ZipFile(reduced) as z:
            self.assertIn("indicators/02A/resultado.csv", z.namelist())
            self.assertIn("priority/03A/resultado.csv", z.namelist())
            self.assertFalse(any(name.startswith("raw/") for name in z.namelist()))
        with self.assertRaises(FileExistsError):
            reduce_zip(self.zip)

    def test_country_and_ids_come_from_metadata(self):
        info = restore_zip(self.zip, self.root / "drive")
        self.assertEqual(Path(info["proyecto"]), self.root / "drive/workspace_restauracion/PAN/territorio_propio/abc123")
        self.assertFalse((Path(info["proyecto"]) / "raw").exists())
        self.assertEqual(info["rasteres_alineados"], 8)

    def test_repeated_recovery_preserves_later_results(self):
        info = restore_zip(self.zip, self.root / "drive")
        later = Path(info["proyecto"]) / "priority/nuevo.csv"
        later.write_text("nuevo")
        self.assertTrue(restore_zip(self.zip, self.root / "drive")["reutilizado"])
        self.assertEqual(later.read_text(), "nuevo")

    def test_existing_different_file_is_not_overwritten(self):
        info = restore_zip(self.zip, self.root / "drive")
        changed = Path(info["proyecto"]) / "reports/control.json"
        changed.write_text("otra versión")
        with self.assertRaises(FileExistsError):
            restore_zip(self.zip, self.root / "drive")
        self.assertEqual(changed.read_text(), "otra versión")

    def test_missing_input_rejected_before_publication(self):
        bad = self.archive("incompleto.zip", omit="processed/dem.tif")
        with self.assertRaisesRegex(ValueError, "incompleto"):
            restore_zip(bad, self.root / "drive")
        self.assertFalse(list((self.root / "drive/workspace_restauracion").glob("*/*/*/config")))

    def test_unsafe_zip_path_rejected(self):
        for i, name in enumerate(["../fuera.txt", "/tmp/fuera.txt", "C:\\fuera.txt"]):
            bad = self.archive(f"ruta_{i}.zip", extra=name)
            with self.assertRaises(ValueError):
                reduce_zip(bad)

    def test_bad_grid_rejected_before_publication(self):
        with rio.open(self.project / "processed/dem.tif", "r+") as ds:
            ds.transform = from_origin(500030, 1000000, 30, 30)
        bad = self.archive("desalineado.zip")
        with self.assertRaisesRegex(ValueError, "desalineado"):
            restore_zip(bad, self.root / "drive")
        self.assertFalse((self.root / "drive/workspace_restauracion/PAN").exists())

    def test_selected_cover_must_be_present(self):
        (self.project / "config/land_cover_selection.json").write_text(json.dumps({
            "output_dir": "processed/coberturas/fuente", "signature": "prueba"}))
        bad = self.archive("sin_cobertura.zip")
        with self.assertRaises(FileNotFoundError):
            restore_zip(bad, self.root / "drive")

    def test_utility_notebook_matches_module(self):
        p = ROOT / "utilidades/recuperar_mi_trabajo.ipynb"
        nb = json.loads(p.read_text())
        self.assertEqual(nb["metadata"]["recuperacion"]["sha256"], sha256(ROOT / "src/recuperacion.py"))
        embedded = next(c for c in nb["cells"] if c["id"] == "funciones")
        self.assertEqual("".join(embedded["source"]), (ROOT / "src/recuperacion.py").read_text().rsplit('\nif __name__ == "__main__":', 1)[0].strip())
        for c in nb["cells"]:
            if c["cell_type"] == "code":
                compile("".join(c["source"]), c["id"], "exec")
                self.assertEqual(c["outputs"], [])


if __name__ == "__main__":
    unittest.main()
