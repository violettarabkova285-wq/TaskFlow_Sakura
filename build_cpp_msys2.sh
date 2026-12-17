#!/usr/bin/env bash
set -e
g++ -shared -O2 -std=c++17 -o taskflow_priority.dll cpp/priority.cpp
echo '[OK] taskflow_priority.dll created.'
