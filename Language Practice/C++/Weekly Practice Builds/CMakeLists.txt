cmake_minimum_required(VERSION 3.16)
project(CppWeeklyBuilds LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(MSVC)
    add_compile_options(/W4)
else()
    add_compile_options(-Wall -Wextra)
endif()

# Each week becomes its own program. New .cpp files are picked up automatically.
foreach(week
        week1_unit_converter
        week2_guessing_game
        week3_bank_account
        week4a_tic_tac_toe
        week4b_mini_vector
        week5_expense_tracker)
    file(GLOB sources CONFIGURE_DEPENDS ${week}/*.cpp ${week}/*.h)
    add_executable(${week} ${sources})
endforeach()
