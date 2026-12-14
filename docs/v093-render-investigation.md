# V0.93 renderer investigation (source only)

V0.90 remains the hardware-tested rollback base. User reports V0.91, V0.92 and live intermediate-surface inspection did not fix the black region. Live inspection intentionally substitutes textures for the displayed frame, so distorted output under that mode is not a fix. The title screenshot shows HUD/logo over the black region; a global viewport resize is not warranted.

Reviewed pinned SDK 678f3ff20ef4229b2653410da7e8328973b2f081, src/x360/deko/destinos.cpp and dibujos.cpp, and prior stderr. Frame 1200 reports a 1280x720 swap/resolve, zero rejected draws, 16681 copies, 13140 EDRAM tile restorations and zero band matches. Frame 1055 includes a 1280x720 input at 0EC80000 and 320x180 input at 0FA54000, followed by a composite. This identifies useful capture points, not the root cause.

SDK VolcarPaso/EscribirPasos save each resolved color surface as a small PPM in capturas/. They require volcando_captura_, set by g_volcar_dibujos_captura at the end of Presentar. The existing Vilgax bridge never requested this capture. Commit ab2448389471364fa2f5945bba1147170850b081 wires an opt-in, single-frame capture request at a configured swap count, creates the directory, and leaves normal presentation unchanged. Default vilgax_capture_frame=0. For a future rebuilt diagnostic only, use vilgax_capture_frame=<positive swap count>, deko_volcar_pasos=1 and nfsmw_nativo_frontal_perezoso=false (to avoid skipping a front-buffer capture); do not set deko_ver_resueltas. No capture or diagnostic mode required in V0.90 rollback. Capture can add overhead on the selected frame.

Restoration bundle locally verified: original V0.90 NRO SHA256 00eb1f0956cc3511f50e9c27fc2b026121ae43c9310aecf6e017dc40c3e6c39a plus exact original Performance TOML. No original game assets, cover or executable committed.

New capture code is source-only, not compiled or tested on hardware in this turn. No V0.93 NRO or fullscreen fix claimed. Compare captures of the first scene resolve, post-process inputs and final composite to locate first appearance of black area before altering shader or copy logic.
