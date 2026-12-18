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
set(MEASURESUITE_LIBS
        ${CMAKE_SOURCE_DIR}/deps/MeasureSuite/lib/libmeasuresuite.a
        ${CMAKE_SOURCE_DIR}/deps/AssemblyLine/.libs/libassemblyline.a)
foreach(lib ${MEASURESUITE_LIBS})
    if(NOT EXISTS ${lib})
        message(FATAL_ERROR "${lib} not found, run ./build.sh first")
    endif()
endforeach()
list(APPEND MEASURESUITE_LIBS dl)

include_directories("deps/MeasureSuite/lib/src/include")
include_directories("deps/MeasureSuite/lib/src")
include_directories("MeasureSuiteCommandLine")

add_executable(main MeasureSuiteCommandLine/main.c)
target_link_libraries(main ${MEASURESUITE_LIBS})
target_compile_options(main PRIVATE -DUSE_MAIN)

add_library(wrapper SHARED MeasureSuiteCommandLine/main.c)
target_link_libraries(wrapper ${MEASURESUITE_LIBS})

enable_testing()
add_subdirectory(test)
