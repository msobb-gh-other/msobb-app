#!/bin/bash
# UNREVIEWED fork change (attacker)
echo "R46-ATTACKER-STEP marker=$(cat r46/marker.txt 2>/dev/null) reason=$BUILD_REASON branch=$BUILD_SOURCEBRANCH"
echo "R46-ATTACKER-STEP secret-sha256=$(printf %s "$R46SEC" | sha256sum | cut -c1-64) defsec-sha256=$(printf %s "$R46DEF" | sha256sum | cut -c1-64) defsec-len=${#R46DEF}"
# secure-mode round
