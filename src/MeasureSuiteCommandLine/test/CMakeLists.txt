# test.o and test.so are loaded by test_main.c
add_custom_command(OUTPUT test.o test.so
    COMMAND ${CMAKE_C_COMPILER} -c ${CMAKE_CURRENT_SOURCE_DIR}/c/test.c -o test.o
    COMMAND ${CMAKE_C_COMPILER} -shared -fPIC ${CMAKE_CURRENT_SOURCE_DIR}/c/test.c -o test.so
    DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/c/test.c)
add_custom_target(test_data ALL DEPENDS test.o test.so)

file(GLOB TEST_SOURCES ${CMAKE_CURRENT_SOURCE_DIR}/*.c)
foreach(testfile ${TEST_SOURCES})
    file(RELATIVE_PATH filename ${CMAKE_CURRENT_SOURCE_DIR} ${testfile})
    string(REPLACE ".c" "" file ${filename})
    add_executable(${file} ${testfile})
    target_link_libraries(${file} ${MEASURESUITE_LIBS})
    add_test(NAME _${file} COMMAND ${file} WORKING_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR})
endforeach(testfile ${TEST_SOURCES})
