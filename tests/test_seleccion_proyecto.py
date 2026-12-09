from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.blocks = []
        for path in sorted((ROOT / "notebooks").glob("*.ipynb")):
            if path.name.startswith("01_"):
                continue
            nb = json.loads(path.read_text())
            source = next("".join(c["source"]) for c in nb["cells"]
                          if c["cell_type"] == "code" and "carpeta_resultados =" in "".join(c["source"]))
            a = source.index('carpeta_resultados =')
            end = 'print("Proyecto seleccionado:", proyecto)'
            b = source.index(end, a) + len(end)
            self.blocks.append(source[a:b])
        self.assertEqual(len(self.blocks), 7)

    def project(self, country, roi, grid):
        p = self.root / "workspace_restauracion" / country / roi / grid
        (p / "config").mkdir(parents=True)
        (p / "config/project_config.yaml").write_text("grid_id: prueba\n")
        return p

    def execute(self, block, input_function, explicit=None):
        ns = dict(Path=Path, RAIZ_PROYECTO=self.root, PROYECTO=explicit, input=input_function)
        output = io.StringIO()
        with redirect_stdout(output):
            exec(compile(block, "seleccion", "exec"), ns)
        return ns["proyecto"], output.getvalue()

    def test_zero_projects_never_prompts_for_an_unknown_path(self):
        for block in self.blocks:
            with self.assertRaisesRegex(FileNotFoundError, "CARPETA_TRABAJO"):
                self.execute(block, lambda _: self.fail("No debe pedir una ruta sin mostrar opciones"))

    def test_one_project_is_selected_without_prompt(self):
        p = self.project("HND", "rio_platano", "abc")
        for block in self.blocks:
            selected, output = self.execute(block, lambda _: self.fail("Un solo proyecto no requiere pregunta"))
            self.assertEqual(selected, p)
            self.assertIn(str(self.root / "workspace_restauracion"), output)

    def test_multiple_projects_show_country_and_validate_index(self):
        a = self.project("HND", "rio_platano", "abc")
        b = self.project("PAN", "subcuencas", "def")
        for block in self.blocks:
            selected, output = self.execute(block, lambda _: "1")
            self.assertEqual(selected, b)
            self.assertIn("HND/rio_platano/abc", output)
            self.assertIn("PAN/subcuencas/def", output)
            with self.assertRaisesRegex(ValueError, "número válido"):
                self.execute(block, lambda _: "99")

    def test_explicit_project_is_validated(self):
        p = self.project("PAN", "subcuencas", "def")
        for block in self.blocks:
            selected, _ = self.execute(block, lambda _: self.fail("No debe preguntar"), p.relative_to(self.root))
            self.assertEqual(selected, p)
            with self.assertRaises(ValueError):
                self.execute(block, lambda _: "", self.root.parent)


if __name__ == "__main__":
    unittest.main()
