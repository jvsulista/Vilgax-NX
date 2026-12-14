#!/usr/bin/env python3
"""Link local game objects relocatably and audit runtime symbol resolution.
Not an executable/NRO build. No guest files are uploaded."""
import argparse
import json
from pathlib import Path
import struct
import subprocess

def verify(p):
    with p.open("rb") as f:
        h = f.read(20)
    if len(h) != 20 or h[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<HH", h, 16) != (1,183):
        raise ValueError(f"Expected ELF64 AArch64 relocatable object: {p}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--objects", type=Path, required=True)
    p.add_argument("--cmake-objects", type=Path, required=True)
    p.add_argument("--runtime", type=Path, required=True)
    p.add_argument("--bin", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--startup", type=Path, nargs="*", default=[])
    a = p.parse_args()
    ld = a.bin.resolve() / "aarch64-none-elf-ld"
    nm = a.bin.resolve() / "aarch64-none-elf-nm"
    files = []
    for i in range(117):
        f = a.objects / f"recomp.{i}.o"
        files.append(f if f.exists() else a.cmake_objects / f"vilgaxnx_recomp.{i}.cpp.obj")
    files += [a.objects / "init.o", a.objects / "register.o"]
    for f in files + a.startup:
        verify(f)
    a.output.mkdir(parents=True, exist_ok=True)
    game, combined = [a.output / n for n in ("game.o","game_runtime.o")]
    subprocess.run([str(ld), "-r", "-o", str(game), *map(str,files)], check=True)
    subprocess.run([str(ld), "-r", "-o", str(combined), str(game),
                    "--whole-archive", str(a.runtime), "--no-whole-archive"], check=True)
    def undefined(f):
        return {line.split()[-1] for line in subprocess.check_output(
            [str(nm),"-u",str(f)],text=True).splitlines() if line.strip()}
    before, after = undefined(game), undefined(combined)
    report = dict(units=len(files), game_bytes=game.stat().st_size,
                  runtime_combined_bytes=combined.stat().st_size,
                  original_undefined=len(before), original_resolved=len(before-after),
                  guest_imports_before=sum(x.startswith("__imp__") for x in before),
                  guest_imports_after=sum(x.startswith("__imp__") for x in after),
                  combined_undefined=len(after), playable=False)
    verify(game); verify(combined)
    if a.startup:
        final = a.output / "game_app_runtime.o"
        subprocess.run([str(ld),"-r","-o",str(final),str(combined),*map(str,a.startup)],check=True)
        verify(final)
        report.update(startup_objects=len(a.startup), app_combined_bytes=final.stat().st_size,
                      app_undefined=len(undefined(final)))
    (a.output/"link-report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
