#!/bin/bash

# Build and test minimal gmsaas-adb container
echo "🔨 Building minimal gmsaas-adb container..."

# Build the image
docker build -t gmsaas-adb-test .

if [ $? -eq 0 ]; then
    echo "✅ Image built successfully!"
else
    echo "❌ Failed to build image"
    exit 1
fi

echo ""
echo "🚀 Starting container..."
docker run -d --name gmsaas-adb-test \
    --privileged \
    -p 5555:5555 \
    gmsaas-adb-test

echo "✅ Container started!"
echo ""
echo "🧪 Running connectivity test..."
./test-connectivity.sh

echo ""
echo "📋 Manual testing commands:"
echo "=========================="
echo ""
echo "# Enter the container:"
echo "docker exec -it gmsaas-adb-test bash"
echo ""
echo "# Test ADB:"
echo "adb version"
echo "adb devices"
echo ""
echo "# Test GMSAAS:"
echo "gmsaas --version"
echo "gmsaas auth status"
echo "gmsaas instances list"
echo ""
echo "# Create and start an emulator:"
echo "gmsaas instances create --device \"Pixel_6_Pro\" --api-level 33 --gms --name \"test-emulator\""
echo "gmsaas instances start --name \"test-emulator\""
echo ""
echo "# Connect via ADB:"
echo "gmsaas instances adb --name \"test-emulator\""
echo "adb connect <IP>:<PORT>"
echo ""
echo "# Test screen capture:"
echo "adb shell screencap /sdcard/screenshot.png"
echo "adb pull /sdcard/screenshot.png"
echo ""
echo "# Stop and remove container:"
echo "docker stop gmsaas-adb-test"
echo "docker rm gmsaas-adb-test" 