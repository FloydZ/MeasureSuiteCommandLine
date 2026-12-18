cmake_minimum_required(VERSION 3.10)
project(MeasureSuiteCommandLine C CXX)

# set some appropriated flags and configurations
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
set(CMAKE_VERBOSE_MAKEFILE ON)



# needed for nvim
set(CMAKE_EXPORT_COMPILE_COMMANDS ON CACHE INTERNAL "")
if(CMAKE_EXPORT_COMPILE_COMMANDS)
    set(CMAKE_CXX_STANDARD_INCLUDE_DIRECTORIES
            ${CMAKE_CXX_IMPLICIT_INCLUDE_DIRECTORIES})
endif()

# compile flags
set(DEBUG_FLAGS "-g -DDEBUG -Wall -Wpedantic -pedantic")
set(RELEASE_FLAGS "-g -O3 -march=native -DDEBUG -Wall -Wpedantic -pedantic")
set(CMAKE_C_FLAGS_DEBUG "${CMAKE_C_FLAGS_DEBUG} ${DEBUG_FLAGS}")
set(CMAKE_C_FLAGS_RELEASE "${CMAKE_C_FLAGS_RELEASE} ${RELEASE_FLAGS}")

# AssemblyLine and MeasureSuite are built by `./build.sh`
set(PKG ${CMAKE_SOURCE_DIR}/src/MeasureSuiteCommandLine)
set(MEASURESUITE_LIBS
        ${PKG}/deps/MeasureSuite/lib/libmeasuresuite.a
        ${PKG}/deps/AssemblyLine/.libs/libassemblyline.a)
foreach(lib ${MEASURESUITE_LIBS})
    if(NOT EXISTS ${lib})
        message(FATAL_ERROR "${lib} not found, run ./build.sh first")
    endif()
endforeach()
list(APPEND MEASURESUITE_LIBS dl)

include_directories("${PKG}/deps/MeasureSuite/lib/src/include")
include_directories("${PKG}/deps/MeasureSuite/lib/src")
include_directories("${PKG}")

add_executable(main ${PKG}/main.c)
target_link_libraries(main ${MEASURESUITE_LIBS})
target_compile_options(main PRIVATE -DUSE_MAIN)

add_library(wrapper SHARED ${PKG}/main.c)
target_link_libraries(wrapper ${MEASURESUITE_LIBS})

enable_testing()
add_subdirectory(${PKG}/test test)
