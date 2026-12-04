#!/usr/bin/env bash
set -o errexit

pip install -r backend/requirements.txt

if [ -f "frontend/package.json" ]; then
  cd frontend
  npm install
  npm run build
fi