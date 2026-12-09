"""Comprueba el material distribuible sin descargar ni ejecutar modelos.

--verify-migration compara además las celdas con la huella anterior a la reorganización.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[1]


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check(root,verify_migration=False):
    root=Path(root)
    registry=json.loads((root/"config/notebooks.json").read_text())["notebooks"]
    expected={Path(r["file"]).name for r in registry}
    actual={p.name for p in (root/"notebooks").glob("*.ipynb")}
    if len(registry)!=8 or actual!=expected:
        raise ValueError(f"Notebooks inesperados o ausentes: {actual ^ expected}")
    migration=json.loads((root/"docs/verificacion/reorganizacion_codigo.json").read_text()) if verify_migration else None
    adaptation_path=root/"docs/verificacion/adaptacion_entornos_codigo.json"
    adaptation=json.loads(adaptation_path.read_text()) if verify_migration and adaptation_path.exists() else None
    try:import nbformat
    except ImportError:nbformat=None
    for row in registry:
        path=root/row["file"];nb=json.loads(path.read_text())
        ids=[c["id"] for c in nb["cells"]]
        if len(ids)!=len(set(ids)):raise ValueError(f"IDs de celda repetidos: {path.name}")
        code={}
        for c in nb["cells"]:
            if c["cell_type"]=="code":
                source="".join(c["source"]);compile(source,f"{path.name}/{c['id']}","exec")
                if c.get("outputs") or c.get("execution_count") is not None:
                    raise ValueError(f"Notebook publicado con salidas o ejecución: {path.name}")
                code[c["id"]]=source
        if nbformat:nbformat.validate(nbformat.from_dict(nb))
        if migration:
            before=migration["notebooks"][path.name]["code_sha256"]
            current=hashlib.sha256(json.dumps(code,sort_keys=True).encode()).hexdigest()
            if current!=before:
                entry=adaptation["notebooks"][path.name] if adaptation else None
                if not entry or entry["before_code_sha256"]!=before or entry["after_code_sha256"]!=current:
                    raise ValueError(f"Cambió código sin trazabilidad: {path.name}")
                original=code.copy()
                for cid in entry["added_code_cells"]:original.pop(cid)
                for cid,change in entry["changed_cells"].items():
                    if hashlib.sha256(original[cid].encode()).hexdigest()!=change["after_sha256"]:
                        raise ValueError(f"Celda de entorno no coincide: {path.name}/{cid}")
                    original[cid]=change["before"]
                if hashlib.sha256(json.dumps(original,sort_keys=True).encode()).hexdigest()!=before:
                    raise ValueError(f"No se conserva la referencia anterior: {path.name}")
    with (root/"config/roi_catalog.csv").open() as f:
        rois=list(csv.DictReader(f))
    if len({r['roi_id'] for r in rois})!=len(rois):raise ValueError("ROI duplicados")
    for r in rois:
        if not (root/r["file_path"]).is_file():raise FileNotFoundError(r["file_path"])
    with (root/"config/coberturas_catalogo_preparado.csv").open() as f:
        covers=list(csv.DictReader(f))
    for row in covers:
        native=root/row["path"];legend=root/row["legend"]
        if not native.is_file() or not legend.is_file():raise FileNotFoundError(row["path"])
        if not row["path"].startswith("data/reference/coberturas/"):
            raise ValueError("El catálogo apunta a un producto de ejecución en vez de una referencia")
        manifest=json.loads((native.parent/"preparacion.json").read_text())
        if digest(native)!=manifest["native_sha256"] or digest(legend)!=manifest["legend_sha256"]:
            raise ValueError(f"Referencia o leyenda modificada: {row['dataset_id']}")
    # Solo enlaces Markdown locales reales; los ejemplos en bloques de código no se interpretan.
    broken=[]
    for p in [*root.glob("*.md"),*root.glob("docs/**/*.md")]:
        text=re.sub(r"```.*?```","",p.read_text(),flags=re.S)
        for target in re.findall(r"\]\(([^)]+)\)",text):
            target=target.strip().strip("<>").split("#",1)[0]
            if not target or "://" in target or target.startswith(("mailto:","data:")):continue
            target=unquote(target)
            if not (p.parent/target).exists():broken.append(f"{p.relative_to(root)} -> {target}")
    if broken:raise ValueError("Enlaces locales rotos:\n"+"\n".join(broken))
    if not (root/"assets/identidad/cintillo_logos.jpeg").is_file():raise FileNotFoundError("Cintillo institucional ausente")
    if "workspace_restauracion/" not in (root/".gitignore").read_text():raise ValueError("Workspace de ejecución sin excluir de Git")
    return dict(notebooks=len(registry),roi=len(rois),cover_sources=len(covers),
                notebook_outputs="limpios",local_links="ok",reference_hashes="ok",
                migration_code=("referencia original preservada; adaptación de entornos trazada" if adaptation else "idéntico") if verify_migration else "no solicitado")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-migration",action="store_true")
    args=parser.parse_args()
    print(json.dumps(check(ROOT,args.verify_migration),ensure_ascii=False,indent=2))


if __name__=="__main__":main()
