#!/bin/bash

# Example Usage Script for GMSAAS ADB Scrcpy Container
# This script demonstrates common usage patterns

set -e

echo "📱 GMSAAS ADB Scrcpy Example Usage"
echo "==================================="

# Check if container is running
if ! docker ps | grep -q gmsaas-adb-scrcpy; then
    echo "❌ Container is not running. Please start it first:"
    echo "   ./quick-start.sh"
    exit 1
fi

echo "✅ Container is running!"

# Function to execute command in container
run_in_container() {
    docker exec -it gmsaas-adb-scrcpy "$@"
}

echo ""
echo "🔧 Example 1: Basic ADB Operations"
echo "----------------------------------"

echo "Checking ADB version..."
run_in_container adb version

echo "Listing connected devices..."
run_in_container adb devices

echo ""
echo "📱 Example 2: GMSAAS Emulator Management"
echo "----------------------------------------"

echo "Checking GMSAAS authentication..."
run_in_container gmsaas auth status

echo "Listing available devices..."
run_in_container gmsaas devices list

echo "Listing your instances..."
run_in_container gmsaas instances list

echo ""
echo "🎮 Example 3: Creating and Managing Emulator"
echo "--------------------------------------------"

# Create a test emulator (commented out to avoid accidental creation)
echo "# Create a test emulator:"
echo "run_in_container gmsaas instances create \\"
echo "  --device \"Pixel_6_Pro\" \\"
echo "  --api-level 33 \\"
echo "  --gms \\"
echo "  --name \"test-emulator\""

echo ""
echo "📺 Example 4: Scrcpy Usage"
echo "---------------------------"

echo "Starting scrcpy (this will open a window)..."
echo "run_in_container scrcpy --video-bit-rate 2M --max-fps 30"

echo ""
echo "🌐 Example 5: Web Interface"
echo "---------------------------"

echo "FastAPI web interface is available at:"
echo "  http://localhost:8080"
echo ""
echo "API documentation is available at:"
echo "  http://localhost:8080/docs"

echo ""
echo "📋 Example 6: Common ADB Commands"
echo "---------------------------------"

echo "Getting device information..."
run_in_container adb shell getprop ro.build.version.release

echo "Taking a screenshot..."
run_in_container adb shell screencap /sdcard/example-screenshot.png
run_in_container adb pull /sdcard/example-screenshot.png ./data/

echo "Screenshot saved to ./data/example-screenshot.png"

echo ""
echo "🔍 Example 7: Troubleshooting Commands"
echo "--------------------------------------"

echo "Checking ADB server status..."
run_in_container adb devices

echo "Checking GMSAAS quota..."
run_in_container gmsaas quota

echo "Checking scrcpy installation..."
run_in_container which scrcpy

echo ""
echo "📚 Example 8: Advanced Usage"
echo "----------------------------"

echo "Monitoring device performance..."
run_in_container adb shell top -n 1

echo "Checking device storage..."
run_in_container adb shell df /sdcard

echo ""
echo "🎯 Example 9: Automated Testing Pattern"
echo "--------------------------------------"

cat << 'EOF'
#!/bin/bash
# Example automated testing script

# Start emulator
gmsaas instances start --name "test-emulator"

# Wait for boot
sleep 30

# Connect ADB
adb connect $(gmsaas instances adb --name "test-emulator" | grep -o '[0-9]\+\.[0-9]\+\.[0-9]\+\.[0-9]\+:[0-9]\+')

# Install test app
adb install test-app.apk

# Run tests
adb shell am start -n com.example.test/.MainActivity

# Take screenshot
adb shell screencap /sdcard/test-result.png
adb pull /sdcard/test-result.png

# Stop emulator
gmsaas instances stop --name "test-emulator"
EOF

echo ""
echo "✅ Examples completed!"
echo ""
echo "📖 For more detailed information, see:"
echo "   - GMSAAS_ADB_MANUAL.md (comprehensive manual)"
echo "   - README.md (project overview)"
echo ""
echo "🚀 To start using the container:"
echo "   ./quick-start.sh" 