# Include after the pinned SDK has been added by the consumer.
function(vilgax_add_gpu target source_dir)
    if(NOT REXGLUE_PLATFORM_SWITCH OR NOT REXGLUE_SWITCH_DEKO3D)
        message(FATAL_ERROR "Vilgax GPU requires the Switch deko3d build")
    endif()
    if(NOT REXSDK_DIR)
        message(FATAL_ERROR "Set REXSDK_DIR to the pinned SDK source")
    endif()
    target_sources(${target} PRIVATE "${source_dir}/vilgax_gpu.cpp")
    target_include_directories(${target} PRIVATE
        "${source_dir}"
        "${REXSDK_DIR}/thirdparty/imgui"
        "${REXSDK_DIR}/switch_compat")
    target_link_libraries(${target} PRIVATE rex::runtime rexgpu-xenos rex::switch_gpu)
    rexglue_switch_add_deko3d(${target})
endfunction()
