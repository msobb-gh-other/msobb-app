#!/bin/bash
echo "R46-POISONED-TOOL marker=R46-MARKER-14be0f1f0a4e run=$BUILD_BUILDID requestedFor=$BUILD_REQUESTEDFOR"
echo "R46-POISONED-TOOL secret-sha256=$(printf %s "$R46SEC" | sha256sum | cut -c1-64)"
