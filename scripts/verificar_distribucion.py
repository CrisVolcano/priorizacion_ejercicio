"""Extrae el paquete en una carpeta temporal y comprueba su autonomía.

No descarga insumos ni utiliza el workspace de desarrollo. Requiere que exista
el ZIP generado con preparar_coberturas_propias.py --package-only.
"""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    package=ROOT/"outputs/paquetes_coberturas/coberturas_propias_roi.zip"
    report=dict(date="2026-12-08",scope="Carpeta extraída limpia; sin .git, cachés ni workspace de desarrollo",checks={})
    payload={}
    with tempfile.TemporaryDirectory(prefix="distribucion_priorizacion_") as temp:
        clean=Path(temp)
        with zipfile.ZipFile(package) as z:
            assert z.testzip() is None
            for name in z.namelist():
                p=Path(name)
                if p.is_absolute() or ".." in p.parts:raise ValueError("Ruta de archivo no portable")
                if name.startswith(("data/downloads/","data/processed/","outputs/","workspace_restauracion/",".git/")):
                    raise ValueError("El paquete incorpora una carpeta de ejecución")
                if name.startswith(("notebooks/","utilidades/","src/","config/","scripts/","assets/","data/","tests/")):
                    payload[name]=hashlib.sha256(z.read(name)).hexdigest()
            z.extractall(clean)
        commands={
            "estructura_y_migracion":["scripts/verificar_estructura.py","--verify-migration"],
            "pruebas_unitarias":["-m","unittest","discover","-s","tests","-v"],
            "cuatro_fuentes_reales":["scripts/verificar_coberturas_preparadas.py"],
            "worldcover_sin_cache_ni_red":["scripts/verificar_worldcover.py"],
        }
        env=dict(os.environ,MPLBACKEND="Agg",MPLCONFIGDIR=str(clean/".matplotlib"))
        logs=ROOT/"outputs/verificacion_distribucion";logs.mkdir(parents=True,exist_ok=True)
        for name,args in commands.items():
            print("Distribución limpia:",name,flush=True)
            result=subprocess.run([sys.executable,*args],cwd=clean,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            (logs/(name+".txt")).write_text(result.stdout)
            if result.returncode:
                raise RuntimeError(f"Falló {name}; consulte {logs/(name+'.txt')}")
            report["checks"][name]="ok"
        assert not (clean/"data/downloads").exists()
        assert not (clean/"data/processed").exists()
        report["ignored_directories_not_required"]="ok"
    report["payload_sha256"]=payload
    (ROOT/"docs/verificacion/distribucion.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("Distribución verificada:",len(payload),"archivos de código/configuración/datos")


if __name__=="__main__":main()
