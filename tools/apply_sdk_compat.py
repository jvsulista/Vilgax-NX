#!/usr/bin/env python3
"""Reapply the hardware-confirmed Vilgax band rule to the pinned public SDK.
No game assets or binary offsets required. Refuse unknown source revisions.
"""
import argparse
import pathlib
import subprocess

PIN = "678f3ff20ef4229b2653410da7e8328973b2f081"
OLD = """    if (d % fila_baldosas == 0 && (d / fila_baldosas) * 32 + alto_destino == r.imagen.alto) {"""
NEW = """    // Vilgax-NX V0.94: the second color band declares the full height.
    // Only the exact pair confirmed on hardware is allowed to alias.
    const bool vilgax_band = !profundidad && ancho == 1280 && pitch == 1280 &&
                             alto_destino == 720 && r.imagen.alto == 720 &&
                             base == 0x0EE60000u && b == 0x0EC80000u &&
                             d == 384ull * 1280 * 4;
    if (d % fila_baldosas == 0 &&
        ((d / fila_baldosas) * 32 + alto_destino == r.imagen.alto || vilgax_band)) {"""
REL = pathlib.Path("src/x360/deko/destinos.cpp")

def patch_text(source):
    if source.count(NEW) == 1 and OLD not in source:
        return source
    if source.count(OLD) != 1 or NEW in source:
        raise ValueError("Unexpected BandaDe source; refusing to patch")
    return source.replace(OLD, NEW)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", required=True, type=pathlib.Path)
    args = parser.parse_args()
    sdk = args.sdk.resolve()
    revision = subprocess.check_output(["git", "-C", str(sdk), "rev-parse", "HEAD"], text=True).strip()
    if revision != PIN:
        parser.error("Unexpected SDK revision: " + revision)
    target = sdk / REL
    original = subprocess.check_output(["git", "-C", str(sdk), "show", PIN + ":" + REL.as_posix()], text=True)
    expected = patch_text(original)
    current = target.read_text(encoding="utf-8")
    if current not in (original, expected):
        parser.error("Unexpected local changes in destinos.cpp; review manually")
    if current != expected:
        target.write_text(expected, encoding="utf-8")
    print("Vilgax V0.94 band compatibility rule present; hardware regression test required.")

if __name__ == "__main__":
    main()
