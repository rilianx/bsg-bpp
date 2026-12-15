cmake_minimum_required(VERSION 3.5)
project(BSG_BPP CXX)

set(CMAKE_CXX_STANDARD 11)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
set(CMAKE_CXX_FLAGS_RELEASE "-O3")

include_directories(
  metasolver
  metasolver/strategies
  problems/clp
)

# ULD.cpp holds the bin class shared with the air cargo variant of BSG from which BSG_BPP derives.
set(BPP_SOURCES
  metasolver/SearchStrategy.cpp
  metasolver/State.cpp
  metasolver/strategies/BSG.cpp
  metasolver/strategies/Greedy.cpp
  problems/clp/Block.cpp
  problems/clp/Container.cpp
  problems/clp/clpState.cpp
  problems/clp/VCS_Function.cpp
  problems/clp/ULD.cpp
)

add_executable(BSG_BPP problems/clp/main_bpp.cpp ${BPP_SOURCES})

# The recombination (--milp) needs HiGHS (https://highs.dev, MIT licence). Without it BSG_BPP builds without --milp.
find_package(highs CONFIG QUIET)
if(highs_FOUND)
  target_link_libraries(BSG_BPP highs::highs)
  target_compile_definitions(BSG_BPP PRIVATE BSG_HIGHS)
  message(STATUS "HiGHS found: BSG_BPP built with --milp")
else()
  message(STATUS "HiGHS not found: BSG_BPP built without --milp (the recombination is disabled)")
endif()
