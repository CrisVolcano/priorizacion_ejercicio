from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class InitialConnectionTests(unittest.TestCase):
    def setUp(self):
        self.cwd = Path.cwd()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(os.chdir, self.cwd)
        self.base = Path(self.temp.name)
        self.cells = []
        for path in sorted((ROOT / "notebooks").glob("*.ipynb")):
            nb = json.loads(path.read_text())
            code = next(c for c in nb["cells"] if c["cell_type"] == "code")
            self.assertEqual(code["id"], "entorno-inicial")
            self.cells.append("".join(code["source"]))

    def test_all_eight_connect_drive_before_creating_work_folder(self):
        self.assertEqual(len(set(self.cells)), 1)
        drive = self.base / "drive/MyDrive"
        mounts = []
        def mount(path):
            mounts.append(path)
            drive.mkdir(parents=True, exist_ok=True)
        colab = types.ModuleType("google.colab")
        colab.drive = types.SimpleNamespace(mount=mount)
        for i, source in enumerate(self.cells):
            target = drive / f"curso_{i}"
            source = source.replace('CARPETA_TRABAJO = "/content/drive/MyDrive/priorizacion_ejercicio"', f'CARPETA_TRABAJO = {str(target)!r}')
            source = source.replace('Path("/content/drive/MyDrive")', f'Path({str(drive)!r})')
            with patch.dict(sys.modules, {"google.colab": colab}), redirect_stdout(io.StringIO()):
                ns = {}; exec(compile(source, "inicio_colab", "exec"), ns)
            self.assertEqual(ns["RAIZ_PROYECTO"], target)
            self.assertEqual(Path.cwd(), target)
            self.assertNotIn("ZIP", source)
        self.assertEqual(mounts, ["/content/drive"] * 8)

    def test_cdse_uses_selected_folder_without_mounting_drive(self):
        target = self.base / "mystorage/curso"
        source = self.cells[0].replace('ENTORNO_TRABAJO = "COLAB"', 'ENTORNO_TRABAJO = "CDSE"')
        source = source.replace('CARPETA_TRABAJO = "/content/drive/MyDrive/priorizacion_ejercicio"', f'CARPETA_TRABAJO = {str(target)!r}')
        colab = types.ModuleType("google.colab")
        colab.drive = types.SimpleNamespace(mount=lambda _: self.fail("CDSE no debe montar Drive"))
        with patch.dict(sys.modules, {"google.colab": colab}), redirect_stdout(io.StringIO()):
            ns = {}; exec(compile(source, "inicio_cdse", "exec"), ns)
        self.assertEqual(ns["RAIZ_PROYECTO"], target)
        self.assertEqual(Path.cwd(), target)

    def test_failed_mount_stops_before_creating_destination(self):
        target = self.base / "no_crear"
        source = self.cells[0].replace('CARPETA_TRABAJO = "/content/drive/MyDrive/priorizacion_ejercicio"', f'CARPETA_TRABAJO = {str(target)!r}')
        def failure(_):
            raise RuntimeError("No se autorizó Drive")
        colab = types.ModuleType("google.colab")
        colab.drive = types.SimpleNamespace(mount=failure)
        with patch.dict(sys.modules, {"google.colab": colab}):
            with self.assertRaisesRegex(RuntimeError, "Drive"):
                exec(compile(source, "inicio_fallido", "exec"), {})
        self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
