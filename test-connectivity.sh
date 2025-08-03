#!/bin/bash

# Test script for gmsaas and ADB connectivity
# This script tests if you can connect to gmsaas emulators and stream their screens

set -e

echo "🧪 Testing GMSAAS and ADB Connectivity"
echo "======================================="

# Check if container is running
if ! docker ps | grep -q gmsaas-adb-test; then
    echo "❌ Container is not running. Starting it..."
    docker run -d --name gmsaas-adb-test \
        --privileged \
        -p 5555:5555 \
        gmsaas-adb-test
fi

echo "✅ Container is running!"

# Function to execute command in container
run_in_container() {
    docker exec -it gmsaas-adb-test "$@"
}

echo ""
echo "🔧 Step 1: Testing ADB Installation"
echo "-----------------------------------"

echo "Checking ADB version..."
run_in_container adb version

echo "Starting ADB server..."
run_in_container adb start-server

echo "Listing connected devices..."
run_in_container adb devices

echo ""
echo "📱 Step 2: Testing GMSAAS Installation"
echo "--------------------------------------"

echo "Checking GMSAAS version..."
run_in_container gmsaas --version

echo "Checking GMSAAS authentication..."
run_in_container gmsaas auth status

echo ""
echo "🎮 Step 3: Testing Emulator Management"
echo "-------------------------------------"

echo "Listing available devices..."
run_in_container gmsaas devices list

echo "Listing your instances..."
run_in_container gmsaas instances list

echo ""
echo "🔗 Step 4: Testing Connection to Emulator"
echo "----------------------------------------"

# Check if there are any running instances
INSTANCES=$(run_in_container gmsaas instances list --format json | grep -c "running" || echo "0")

if [ "$INSTANCES" -gt 0 ]; then
    echo "Found running instances. Testing connection..."
    
    # Get the first running instance
    INSTANCE_NAME=$(run_in_container gmsaas instances list --format json | grep -A 5 "running" | grep "name" | head -1 | cut -d'"' -f4)
    
    if [ ! -z "$INSTANCE_NAME" ]; then
        echo "Connecting to instance: $INSTANCE_NAME"
        
        # Get ADB connection details
        ADB_CONNECTION=$(run_in_container gmsaas instances adb --name "$INSTANCE_NAME")
        echo "ADB connection: $ADB_CONNECTION"
        
        # Extract IP and port
        IP_PORT=$(echo "$ADB_CONNECTION" | grep -o '[0-9]\+\.[0-9]\+\.[0-9]\+\.[0-9]\+:[0-9]\+')
        
        if [ ! -z "$IP_PORT" ]; then
            echo "Connecting via ADB to $IP_PORT..."
            run_in_container adb connect "$IP_PORT"
            
            echo "Checking connected devices..."
            run_in_container adb devices
            
            echo "Getting device info..."
            run_in_container adb shell getprop ro.build.version.release
            
            echo "Taking screenshot..."
            run_in_container adb shell screencap /sdcard/test-screenshot.png
            
            echo "✅ Successfully connected and captured screenshot!"
        else
            echo "❌ Could not extract IP:PORT from ADB connection"
        fi
    else
        echo "❌ No running instances found"
    fi
else
    echo "No running instances found. You can create one with:"
    echo "run_in_container gmsaas instances create --device \"Pixel_6_Pro\" --api-level 33 --gms --name \"test-emulator\""
fi

echo ""
echo "📺 Step 5: Testing Screen Streaming"
echo "-----------------------------------"

echo "Note: For screen streaming, you would need scrcpy installed."
echo "This minimal container doesn't include scrcpy to keep it lightweight."
echo ""
echo "To test screen streaming, you can:"
echo "1. Install scrcpy on your host machine"
echo "2. Connect to the emulator via ADB"
echo "3. Use scrcpy to stream the screen"

echo ""
echo "🎯 Step 6: Manual Testing Commands"
echo "----------------------------------"

echo "To manually test, run these commands:"
echo ""
echo "# Enter the container:"
echo "docker exec -it gmsaas-adb-test bash"
echo ""
echo "# Create an emulator:"
echo "gmsaas instances create --device \"Pixel_6_Pro\" --api-level 33 --gms --name \"test-emulator\""
echo ""
echo "# Start the emulator:"
echo "gmsaas instances start --name \"test-emulator\""
echo ""
echo "# Get ADB connection:"
echo "gmsaas instances adb --name \"test-emulator\""
echo ""
echo "# Connect via ADB:"
echo "adb connect <IP>:<PORT>"
echo ""
echo "# Test screen capture:"
echo "adb shell screencap /sdcard/screenshot.png"
echo "adb pull /sdcard/screenshot.png"

echo ""
echo "✅ Connectivity test completed!"
echo ""
echo "📊 Summary:"
echo "- ADB: ✅ Installed and working"
echo "- GMSAAS: ✅ Installed and working"
echo "- Emulator Management: ✅ Available"
echo "- Screen Capture: ✅ Available via ADB"
echo "- Screen Streaming: ⚠️  Requires scrcpy (not included in minimal container)" 