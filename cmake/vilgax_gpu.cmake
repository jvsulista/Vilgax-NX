# Include after the pinned SDK has been added by the consumer.
function(vilgax_add_gpu target source_dir)
    if(NOT REXGLUE_PLATFORM_SWITCH OR NOT REXGLUE_SWITCH_DEKO3D)
        message(FATAL_ERROR "Vilgax GPU requires the Switch deko3d build")
    endif()
    if(NOT REXSDK_DIR)
        message(FATAL_ERROR "Set REXSDK_DIR to the pinned SDK source")
    endif()
    # XenosRecomp GLSL implementation and raw-microcode adapter from pinned xbox360-nx.
    if(NOT VILGAX_XENOS_DIR OR NOT EXISTS "${VILGAX_XENOS_DIR}/halo3/src/halo3_traductor.cpp")
        message(FATAL_ERROR "Set VILGAX_XENOS_DIR to the pinned xbox360-nx source checkout (see docs/v018.md)")
    endif()
    set(prelude "${VILGAX_XENOS_DIR}/shaders/XenosRecomp/shader_common.glsl")
    file(READ "${prelude}" VILGAX_PRELUDE)
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${prelude}")
    file(CONFIGURE OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/vilgax-translator/halo3_preludio_glsl.h"
        CONTENT "#pragma once\ninline constexpr char kPreludioGlsl[] = R\"preludio(@VILGAX_PRELUDE@)preludio\";\n" @ONLY)
    target_sources(${target} PRIVATE "${VILGAX_XENOS_DIR}/halo3/src/halo3_traductor.cpp")
    target_include_directories(${target} PRIVATE
        "${VILGAX_XENOS_DIR}/halo3/src"
        "${CMAKE_CURRENT_BINARY_DIR}/vilgax-translator"
        "${REXSDK_DIR}/thirdparty/xxHash")
    target_sources(${target} PRIVATE "${source_dir}/vilgax_gpu.cpp")
    target_include_directories(${target} PRIVATE
        "${source_dir}"
        "${REXSDK_DIR}/thirdparty/imgui"
        "${REXSDK_DIR}/switch_compat")
    target_link_libraries(${target} PRIVATE rex::runtime rexgpu-xenos rex::switch_gpu)
    rexglue_switch_add_deko3d(${target})
endfunction()
