# -*- coding: utf-8 -*-
"""Build ClickfinderProgramGuide.dll (VB.NET, AnyCPU, .NET 4.7.2) against MediaPortal 1.39.

Uses the Visual Studio BuildTools MSBuild; TargetFrameworkRootPath defaults to the
extracted Microsoft.NETFramework.ReferenceAssemblies.net472 package in
C:\\OpenCode\\mp-tools\\refasm\\pkg\\build\\. The built DLL is copied to
bin\\Release\\ClickfinderProgramGuide.dll (the path used by tools/build_template.py).
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = next(
    os.path.join(ROOT, name) for name in os.listdir(ROOT)
    if os.path.isdir(os.path.join(ROOT, name))
    and any(f.endswith(".vbproj") for f in os.listdir(os.path.join(ROOT, name)))
)
VBPROJ = next(os.path.join(PROJECT, f) for f in os.listdir(PROJECT) if f.endswith(".vbproj"))
MSBUILD_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\MSBuild\Current\Bin\MSBuild.exe",
    r"C:\Program Files\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\MSBuild.exe",
    r"C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\MSBuild.exe",
    r"C:\Program Files\Microsoft Visual Studio\2022\Professional\MSBuild\Current\Bin\MSBuild.exe",
]
REFASM = r"C:\OpenCode\mp-tools\refasm\pkg\build"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--msbuild", default=next((p for p in MSBUILD_CANDIDATES if os.path.isfile(p)), "msbuild"))
    parser.add_argument("--refasm", default=REFASM)
    args = parser.parse_args()

    obj = os.path.join(PROJECT, "obj", "portbuild")
    if os.path.isdir(obj):
        shutil.rmtree(obj)
    cmd = [args.msbuild, VBPROJ, "/nologo", "/v:q", "/p:Configuration=Release", "/p:Platform=AnyCPU",
           "/p:TargetFrameworkRootPath=" + args.refasm.rstrip("\\") + "\\",
           "/t:Rebuild",
           "/p:OutputPath=obj\\portbuild\\"]
    print(" ".join(cmd))
    res = subprocess.run(cmd)
    if res.returncode != 0:
        raise SystemExit(res.returncode)
    built = os.path.join(obj, "ClickfinderProgramGuide.dll")
    target = os.path.join(PROJECT, "bin", "Release", "ClickfinderProgramGuide.dll")
    shutil.copyfile(built, target)
    shutil.rmtree(obj, ignore_errors=True)
    print("built -> %s (%d bytes)" % (target, os.path.getsize(target)))


if __name__ == "__main__":
    main()
