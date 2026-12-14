#!/usr/bin/env python3
"""Compile real generated partitions for ARM64 checks, preserving completed outputs.

This is not the final CMake link set. Use the full consistent target build for a game executable.
"""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import shlex
import struct
import subprocess

def valid_object(path):
    try:
        with path.open("rb") as f:
            h = f.read(20)
        return h[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", h, 16) == (1, 183)
    except (OSError, struct.error):
        return False

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--end", type=int, default=117)
    p.add_argument("--jobs", type=int, default=3)
    a = p.parse_args()
    if not (0 <= a.start < a.end <= 117 and 1 <= a.jobs <= 16):
        p.error("Invalid partition range or worker count")
    build, out = a.build.resolve(), a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    sdk_line = next((x for x in (build / 'CMakeCache.txt').read_text().splitlines()
                     if x.startswith('REXSDK_DIR:PATH=')), '')
    if not sdk_line:
        p.error('Missing REXSDK_DIR in CMake cache')
    compat = Path(sdk_line.split('=', 1)[1]) / 'switch_compat'
    if not compat.is_dir():
        p.error('Missing Switch compatibility headers')

    def one(i):
        name = f"vilgaxnx_recomp.{i}.cpp"
        target = f"CMakeFiles/vilgaxnx_recomp.dir/generated/default/{name}.obj"
        raw = subprocess.check_output(["ninja", "-C", str(build), "-t", "commands", target], text=True)
        cmd = shlex.split(raw.strip().splitlines()[-1])
        if not cmd or not any("aarch64-none-elf-g++" in x for x in cmd[:3]):
            raise ValueError("Not a devkitA64 compiler command")
        dst = out / f"recomp.{i}.o"
        tmp = out / f"recomp.{i}.tmp"
        stamp = out / f"recomp.{i}.json"
        args = []
        j = 0
        while j < len(cmd):
            x = cmd[j]; j += 1
            if x in ("-MT", "-MF"):
                j += 1; continue
            if x == "-o":
                j += 1; args.extend(["-o", str(tmp)]); continue
            if x == "-include" and j < len(cmd) and "cmake_pch" in cmd[j]:
                j += 1; continue
            if x in ("-MD", "-MMD", "-Winvalid-pch"):
                continue
            args.append("-O1" if x == "-O3" else x)
        args.extend(['-DSPDLOG_NO_TZ_OFFSET', '-isystem', str(compat)])
        sources = [Path(x) for x in args if x.endswith(name)]
        if len(sources) != 1:
            raise ValueError("Cannot identify generated source")
        source = sources[0] if sources[0].is_absolute() else build / sources[0]
        # Include generated headers in the fingerprint; external SDK changes
        # require a new output directory, as documented.
        digest = hashlib.sha256(json.dumps(args).encode())
        for f in [source] + sorted(source.parent.glob("*.h")):
            digest.update(f.read_bytes())
        sig = digest.hexdigest()
        if valid_object(dst) and stamp.is_file() and stamp.read_text().strip() == sig:
            return i, True, "cached"
        with (out / f"recomp.{i}.log").open("w") as log:
            proc = subprocess.run(args, cwd=build, stdout=log, stderr=subprocess.STDOUT)
        if proc.returncode or not valid_object(tmp):
            tmp.unlink(missing_ok=True)
            return i, False, "see compiler log"
        tmp.replace(dst)
        stamp.write_text(sig + "\n")
        return i, True, f"{dst.stat().st_size} bytes"

    failed = False
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for f in concurrent.futures.as_completed([pool.submit(one,i) for i in range(a.start,a.end)]):
            i, ok, message = f.result()
            failed |= not ok
            print(i, "OK" if ok else "FAIL", message, flush=True)
    return int(failed)

if __name__ == "__main__":
    raise SystemExit(main())
