#!/usr/bin/env python3
"""Apply the GPU bridge to the generated project. Not a playable build."""
import argparse
from pathlib import Path
import shutil

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", type=Path, required=True)
    a = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    project = a.project.resolve()
    app = project / "src/vilgaxnx_app.h"
    cmake = project / "CMakeLists.txt"
    s, c = app.read_text(), cmake.read_text()
    hook = """#ifdef __SWITCH__
  void OnPreSetup(rex::RuntimeConfig& config) override {
    config.gpu_plugin.clear();
    config.graphics = vilgax::CreateGpu();
  }
#endif"""
    includes = """#include <rex/rex_app.h>
#ifdef __SWITCH__
#include "gpu/vilgax_gpu.h"
#include <rex/runtime.h>
#endif"""
    if hook not in s:
        if s.count("// void OnPreSetup(rex::RuntimeConfig& config) override {}") != 1:
            p.error("Unexpected application hook; merge manually")
        s = s.replace("// void OnPreSetup(rex::RuntimeConfig& config) override {}", hook)
    if includes not in s:
        if s.count("#include <rex/rex_app.h>") != 1:
            p.error("Unexpected app header layout")
        s = s.replace("#include <rex/rex_app.h>", includes)
    block = """
if(REXGLUE_PLATFORM_SWITCH AND REXGLUE_SWITCH_DEKO3D)
    include(cmake/vilgax_gpu.cmake)
    vilgax_add_gpu(vilgaxnx "${CMAKE_CURRENT_SOURCE_DIR}/src/gpu")
    rexglue_switch_add_nro(vilgaxnx
        NAME "Vilgax-NX" AUTHOR "JV" VERSION "0.18.0")
endif()
"""
    if block not in c:
        if c.count("rexglue_setup_target(vilgaxnx)") != 1:
            p.error("Unexpected generated CMake target")
        c += block
    (project / "src/gpu").mkdir(parents=True, exist_ok=True)
    (project / "cmake").mkdir(exist_ok=True)
    for name in ("vilgax_gpu.h", "vilgax_gpu.cpp"):
        shutil.copyfile(root / "src/gpu" / name, project / "src/gpu" / name)
    shutil.copyfile(root / "cmake/vilgax_gpu.cmake", project / "cmake/vilgax_gpu.cmake")
    app.write_text(s)
    cmake.write_text(c)
    print("GPU adapter, runtime translator and NRO packaging wired. Full build and gameplay verification pending.")

if __name__ == "__main__":
    main()
