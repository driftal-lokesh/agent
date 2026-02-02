#!/bin/bash
# Build script for Cloud Foundry deployment

set -e

echo "Building frontend..."
cd frontend
npm install
npm run build

echo "Copying frontend build to backend/static..."
cd ..
mkdir -p backend/static
cp -r frontend/dist/* backend/static/

echo "Build complete! Frontend files are in backend/static/"
echo "Ready to deploy with: cf push"

