#!/bin/bash
# Create temp directory for localStorage if it doesn't exist
mkdir -p /tmp
export NODE_OPTIONS="--localstorage-file=/tmp/react-localstorage.json"
npm start

