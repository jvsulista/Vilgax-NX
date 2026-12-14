#!/usr/bin/env python3
"""Initialize and recompile the verified local game with ReXGlue 0.10 CLI."""
import argparse
import pathlib
import shutil
import subprocess
import sys
from verify_xex import inspect

def run(command, log, cwd):
    print("Executing:", command[1], flush=True)
    with log.open("wb") as f:
        result = subprocess.run(command, cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
    if result.returncode:
        print(f"Failed ({result.returncode}): {log}", file=sys.stderr)
        return result.returncode
    return 0

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--game", required=True, type=pathlib.Path)
    p.add_argument("--project", required=True, type=pathlib.Path)
    p.add_argument("--rexglue", default="rexglue")
    args = p.parse_args()
    game, project = args.game.resolve(), args.project.resolve()
    xex = game / "default.xex"
    if not inspect(xex)["known_build"]:
        p.error("Unrecognized game build")
    exe = shutil.which(args.rexglue)
    if not exe:
        p.error("ReXGlue host executable not found")
    exe = str(pathlib.Path(exe).resolve())
    if project == game or game in project.parents or project in game.parents:
        p.error("Keep game and generated project in separate directories")
    if project.exists():
        p.error("Choose a new project directory; existing files will not be overwritten")
    project.mkdir(parents=True)
    rc = run([exe, "init", "--project-name", "VilgaxNX", "--xex-path", str(xex),
              "--game-root", str(game), "--project-root", str(project)],
             project / "init.log", project)
    if rc:
        return rc
    manifests = list(project.glob("*_manifest.toml"))
    if len(manifests) != 1:
        print("Expected exactly one generated manifest", file=sys.stderr)
        return 2
    hints = pathlib.Path(__file__).resolve().parents[1] / "config" / "functions.toml"
    shutil.copyfile(hints, project / "functions.toml")
    manifest = manifests[0]
    original = manifest.read_text(encoding="utf-8")
    if original.count("includes = []") != 1:
        p.error("Unexpected SDK manifest layout; review before applying entry hints")
    manifest.write_text(original.replace("includes = []", 'includes = ["functions.toml"]'), encoding="utf-8")
    rc = run([exe, "codegen", str(manifest)], project / "codegen.log", project)
    if rc:
        return rc
    files = list((project / "generated").rglob("*.cpp"))
    if not files:
        print("Codegen exited successfully but no generated C++ found", file=sys.stderr)
        return 3
    print(f"Generated C++ files: {len(files)}. This is not a playable build.")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
