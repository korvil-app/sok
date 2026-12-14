#!/usr/bin/env bash
# S.O.K. em Bash — saude = iasOnline / totalIas * 100
saudesistema() { echo $(( $1 + $2 )); }
echo "S.O.K.: $(saudesistema 2 3)"
