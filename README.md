# Vilgax-NX
Experimental native Nintendo Switch recompilation of Ben 10 Alien Force: Vilgax Attacks (Xbox 360). Switch 1 / ARM64 / Horizon OS. Target 30 FPS first; 60 FPS subject to hardware profiling.

## v0.01 — input verified, not playable
The user-provided GOD archive was inspected and default.xex extracted locally. No recompiled game code or NRO exists yet.

- Title ID: 445007F1
- Media ID: 0EF8DB5B
- XEX2 size: 8658944 bytes
- SHA-256: 8c86dbc955bbc735152f791c53ccf385cca0cf83c1c938d3f3b76dce3098da06
- Image base: 0x82000000; entry point: 0x8241AFF8

## Pipeline
1. Unpack a lawfully owned GOD backup locally and extract its XDVDFS files.
2. Validate the executable with tools/verify_xex.py.
3. Initialize a ReXGlue project and run host-side codegen using https://docs.rexglue.com/getting-started/.
4. Integrate https://github.com/nx-mod/rexglue-sdk-nx (switch branch), deko3d and platform services.
5. Resolve title-specific imports, GPU/shaders, assets, input, audio, saves.
6. Cross-compile with devkitA64/libnx and test on Switch.

No proprietary game files, generated game code, keys or binaries are distributed. Keep original game files and generated code local. No FPS results have been measured.
