"""ZIP de continuidad sin raw y recuperación de proyectos, sin recalcular datos.

La reducción utiliza únicamente la biblioteca estándar de Python.
La recuperación necesita PyYAML y rasterio para comprobar configuración y grilla.
"""
from pathlib import Path, PurePosixPath
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import zipfile

FOLDERS = {"config", "grid", "processed", "reports", "roi", "indicators", "priority"}
REQUIRED = {
    "config/project_config.yaml", "grid/roi_mask.tif", "grid/context_mask.tif",
    "roi/roi_validado.gpkg", "roi/roi_contexto.gpkg",
    *{f"processed/{name}.tif" for name in (
        "dem", "forest_2020", "forest_loss_year", "hansen_datamask",
        "ndvi_p10", "ndvi_valid_quarters")},
    "processed/rivers.gpkg",
}


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _members(archive):
    """Acepta raíz plana, grid_id o jerarquía completa, para un solo proyecto."""
    files = {}
    for item in archive.infolist():
        name = item.filename
        p = PurePosixPath(name)
        if (p.is_absolute() or ".." in p.parts or "\\" in name
                or "\x00" in name or (p.parts and ":" in p.parts[0])):
            raise ValueError("El ZIP contiene una ruta no válida: " + name)
        if stat.S_ISLNK(item.external_attr >> 16):
            raise ValueError("El ZIP contiene enlaces simbólicos")
        if item.is_dir():
            continue
        if str(p) in files:
            raise ValueError("El ZIP contiene rutas duplicadas: " + name)
        files[str(p)] = item
    configs = [p for p in files if PurePosixPath(p).parts[-2:] == ("config", "project_config.yaml")]
    if len(configs) != 1:
        raise ValueError("Seleccione un ZIP con un solo proyecto y config/project_config.yaml")
    prefix = PurePosixPath(configs[0]).parent.parent
    selected = {}
    for name, item in files.items():
        try:
            rel = PurePosixPath(name).relative_to(prefix)
        except ValueError:
            continue
        if rel.parts and rel.parts[0] in FOLDERS:
            selected[str(rel)] = item
    missing = REQUIRED - selected.keys()
    if missing:
        raise ValueError("ZIP incompleto; faltan: " + ", ".join(sorted(missing)))
    return selected


def reduce_zip(source, destination=None):
    """Conserva productos y coberturas; excluye raw. Nunca modifica el original."""
    source = Path(source).expanduser().resolve()
    destination = Path(destination).expanduser().resolve() if destination else source.with_name(source.stem + "_continuidad.zip")
    if destination == source or destination.exists():
        raise FileExistsError("El destino ya existe o coincide con el ZIP original: " + str(destination))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source) as original:
        selected = _members(original)
        with tempfile.TemporaryDirectory(prefix=".zip_continuidad_", dir=destination.parent) as tmp:
            output = Path(tmp) / "continuidad.zip"
            with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=3, allowZip64=True) as reduced:
                for rel, item in selected.items():
                    with original.open(item) as a, reduced.open(rel, "w", force_zip64=True) as b:
                        shutil.copyfileobj(a, b, 1024 * 1024)
            with zipfile.ZipFile(output) as check:
                if check.testzip() is not None:
                    raise ValueError("No se pudo verificar el ZIP reducido")
            # No reemplazar un destino creado durante la preparación.
            if destination.exists():
                raise FileExistsError(destination)
            output.replace(destination)
    return {"zip": str(destination), "archivos": len(selected),
            "original_mb": round(source.stat().st_size / 1e6, 2),
            "continuidad_mb": round(destination.stat().st_size / 1e6, 2)}


def _configuration(text):
    import yaml
    cfg = yaml.safe_load(text)
    if not isinstance(cfg, dict):
        raise ValueError("Configuración de proyecto inválida")
    for key in ("country_code", "roi_id", "grid_id"):
        if not isinstance(cfg.get(key), str) or not re.fullmatch(r"[A-Za-z0-9_-]+", cfg[key]):
            raise ValueError("Identificador ausente o inválido: " + key)
    if not isinstance(cfg.get("grid"), dict):
        raise ValueError("Falta la configuración de la cuadrícula")
    return cfg


def _inside(root, relative):
    relative = Path(relative)
    p = (root / relative).resolve()
    if relative.is_absolute() or not p.is_relative_to(root.resolve()):
        raise ValueError("Ruta fuera del proyecto: " + str(relative))
    return p


def validate_project(project):
    import rasterio as rio
    project = Path(project).resolve()
    missing = [name for name in REQUIRED if not (project / name).is_file()]
    if missing:
        raise ValueError("Faltan productos: " + ", ".join(sorted(missing)))
    cfg = _configuration((project / "config/project_config.yaml").read_text())
    grid = cfg["grid"]
    with rio.open(project / "grid/roi_mask.tif") as ds:
        expected = ds.crs, ds.transform, ds.shape
        if (ds.shape != (grid["height"], grid["width"])
                or tuple(ds.transform)[:6] != tuple(grid["transform"])
                or ds.crs != rio.crs.CRS.from_user_input(grid.get("crs_wkt") or grid["crs"])):
            raise ValueError("La máscara no coincide con la configuración")
    count = 0
    for folder in ("grid", "processed"):
        for path in (project / folder).rglob("*.tif"):
            with rio.open(path) as ds:
                if (ds.crs, ds.transform, ds.shape) != expected:
                    raise ValueError("Ráster desalineado: " + str(path.relative_to(project)))
            count += 1
    selection_path = project / "config/land_cover_selection.json"
    cover = None
    if selection_path.exists():
        selection = json.loads(selection_path.read_text())
        folder = _inside(project, selection["output_dir"])
        manifest = json.loads((folder / "manifest.json").read_text())
        if manifest["signature"] != selection["signature"]:
            raise ValueError("La selección de coberturas no coincide con sus productos")
        expected_files = {"land_cover_source.tif", "land_use_groups.tif", "legend.csv",
                          f"forest_context_{manifest['year']}.tif"}
        hashes = manifest.get("file_hashes", {})
        if not expected_files <= hashes.keys():
            raise ValueError("Manifiesto de coberturas incompleto")
        for name, expected_hash in hashes.items():
            path = _inside(folder, name)
            if not path.is_file() or sha256(path) != expected_hash:
                raise ValueError("Cobertura ausente o modificada: " + name)
        for key, path in (("roi_sha256", "grid/roi_mask.tif"), ("context_sha256", "grid/context_mask.tif")):
            if sha256(project / path) != manifest[key]:
                raise ValueError("Las coberturas pertenecen a otras máscaras")
        cover = manifest["dataset_id"]
    return {"country_code": cfg["country_code"], "roi_id": cfg["roi_id"],
            "grid_id": cfg["grid_id"], "rasteres_alineados": count, "cobertura": cover}


def restore_zip(source, project_root):
    """Restaura sin raw, valida antes de publicar y reutiliza copias idénticas."""
    source = Path(source).expanduser().resolve()
    root = Path(project_root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    workspace = root / "workspace_restauracion"
    workspace.mkdir(exist_ok=True)
    if workspace.is_symlink():
        raise ValueError("El espacio de trabajo no debe ser un enlace simbólico")
    with zipfile.ZipFile(source) as archive:
        selected = _members(archive)
        cfg = _configuration(archive.read(selected["config/project_config.yaml"]).decode("utf-8-sig"))
        relative = Path(cfg["country_code"]) / cfg["roi_id"] / cfg["grid_id"]
        target = _inside(workspace, relative)
        total = sum(i.file_size for i in selected.values())
        if shutil.disk_usage(workspace).free < total + 20 * 1024 * 1024:
            raise OSError("Espacio insuficiente para recuperar el proyecto")
        with tempfile.TemporaryDirectory(prefix=".recuperacion_", dir=workspace) as tmp:
            stage = Path(tmp) / "proyecto"
            stage.mkdir()
            for rel, item in selected.items():
                path = _inside(stage, rel)
                path.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(item) as a, path.open("wb") as b:
                    shutil.copyfileobj(a, b, 1024 * 1024)
            summary = validate_project(stage)
            hashes = {rel: sha256(stage / rel) for rel in selected}
            if target.exists():
                for rel, expected_hash in hashes.items():
                    existing = _inside(target, rel)
                    if not existing.is_file() or sha256(existing) != expected_hash:
                        raise FileExistsError("Ya existe un proyecto distinto o incompleto en " + str(target)
                                              + ". No se sobrescribió. Revise la carpeta antes de continuar.")
                reused = True
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                report = dict(summary, archivo_origen=source.name, sha256_archivos=hashes,
                              alcance="Recuperación; no recalcula ni valida ecológicamente los modelos")
                (stage / "reports").mkdir(exist_ok=True)
                (stage / "reports/recuperacion.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
                stage.rename(target)
                reused = False
    marker = root / "config/proyecto_recuperado.json"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(json.dumps({"proyecto": str(target.relative_to(root)), **summary}, ensure_ascii=False, indent=2) + "\n")
    return {**summary, "proyecto": str(target), "reutilizado": reused,
            "archivos": len(selected), "raw_excluido": True}


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Crea un ZIP de continuidad sin descargas ni cachés (raw).")
    parser.add_argument("zip", nargs="?", help="ZIP original; sin argumento abre un selector local")
    parser.add_argument("--salida", help="ZIP reducido nuevo; el original nunca se modifica")
    args = parser.parse_args()
    source = args.zip
    if not source:
        try:
            import tkinter as tk
            from tkinter.filedialog import askopenfilename
            window = tk.Tk(); window.withdraw()
            source = askopenfilename(title="Seleccione el ZIP original del código 01", filetypes=[("Archivo ZIP", "*.zip")])
            window.destroy()
        except Exception:
            source = input("Ruta del ZIP original: ").strip().strip('"')
    if not source:
        print("Sin selección. No se modificó ningún archivo.")
        return
    print("Preparando el ZIP ligero. Puede tardar unos minutos…", flush=True)
    print(json.dumps(reduce_zip(source, args.salida), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
