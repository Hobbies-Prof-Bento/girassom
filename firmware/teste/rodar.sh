#!/bin/bash
# Compila o firmware com um Arduino falso e roda a simulacao. Precisa so de g++.
cd "$(dirname "$0")"
g++ -std=c++17 -O1 -g -Wall -Wextra -Wno-unused-parameter -fsanitize=address,undefined -I. simulador.cpp -o /tmp/girassom_sim && /tmp/girassom_sim
