# GMSAAS ADB Interaction Manual

This manual provides comprehensive instructions for interacting with Google Mobile Services (GMS) Android emulators using ADB (Android Debug Bridge) in a Docker environment.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Building the Docker Image](#building-the-docker-image)
3. [Running the Container](#running-the-container)
4. [GMSAAS Emulator Management](#gmsaas-emulator-management)
5. [ADB Commands for Emulator Control](#adb-commands-for-emulator-control)
6. [Scrcpy Integration](#scrcpy-integration)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Usage](#advanced-usage)

## Prerequisites

- Docker installed on your system
- At least 8GB RAM available for Docker
- 20GB free disk space
- Internet connection for downloading Android SDK components

## Building the Docker Image

```bash
# Navigate to the project directory
cd /path/to/fastapi_webrtc_2

# Build the Docker image
docker build -t gmsaas-adb-scrcpy .

# The build process may take 15-30 minutes due to Android SDK and scrcpy compilation
```

## Running the Container

```bash
# Run the container with necessary privileges
docker run -it --rm \
  --privileged \
  --device=/dev/bus/usb \
  -p 8080:8080 \
  -p 8888:8888 \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -e DISPLAY=$DISPLAY \
  gmsaas-adb-scrcpy

# For headless operation (no GUI)
docker run -it --rm \
  --privileged \
  --device=/dev/bus/usb \
  -p 8080:8080 \
  -p 8888:8888 \
  gmsaas-adb-scrcpy
```

## GMSAAS Emulator Management

### 1. Installing GMSAAS

The Docker image includes gmsaas, but you can verify the installation:

```bash
# Inside the container
gmsaas --version
```

### 2. Authentication

```bash
# Login to your Google account (required for GMSAAS)
gmsaas auth login

# Check authentication status
gmsaas auth status
```

### 3. Creating and Managing Emulators

```bash
# List available devices
gmsaas devices list

# Create a new emulator instance
gmsaas instances create \
  --device "Pixel_6_Pro" \
  --api-level 33 \
  --gms \
  --name "my-test-emulator"

# List your instances
gmsaas instances list

# Start an emulator instance
gmsaas instances start --name "my-test-emulator"

# Stop an emulator instance
gmsaas instances stop --name "my-test-emulator"

# Delete an emulator instance
gmsaas instances delete --name "my-test-emulator"
```

### 4. Getting Connection Details

```bash
# Get ADB connection details for an instance
gmsaas instances adb --name "my-test-emulator"

# This will output something like:
# adb connect 10.0.0.1:5555
```

## ADB Commands for Emulator Control

### 1. Basic ADB Operations

```bash
# Check ADB version
adb version

# Start ADB server
adb start-server

# Kill ADB server
adb kill-server

# List connected devices
adb devices

# Connect to a specific emulator
adb connect <IP>:<PORT>

# Disconnect from emulator
adb disconnect <IP>:<PORT>
```

### 2. Device Information

```bash
# Get device properties
adb shell getprop

# Get Android version
adb shell getprop ro.build.version.release

# Get device model
adb shell getprop ro.product.model

# Get screen resolution
adb shell wm size

# Get screen density
adb shell wm density
```

### 3. File Operations

```bash
# Push file to device
adb push local_file.txt /sdcard/

# Pull file from device
adb pull /sdcard/remote_file.txt ./

# List files in directory
adb shell ls /sdcard/

# Remove file
adb shell rm /sdcard/file.txt
```

### 4. App Management

```bash
# Install APK
adb install app.apk

# Install APK with specific flags
adb install -r -d app.apk

# Uninstall app
adb uninstall com.example.app

# List installed packages
adb shell pm list packages

# List third-party packages only
adb shell pm list packages -3
```

### 5. Input Simulation

```bash
# Tap at coordinates
adb shell input tap 500 500

# Type text
adb shell input text "Hello World"

# Key events
adb shell input keyevent KEYCODE_HOME
adb shell input keyevent KEYCODE_BACK
adb shell input keyevent KEYCODE_MENU

# Swipe gesture
adb shell input swipe 100 500 400 500

# Long press
adb shell input touchscreen swipe 500 500 500 500 1000
```

### 6. Screenshot and Recording

```bash
# Take screenshot
adb shell screencap /sdcard/screenshot.png
adb pull /sdcard/screenshot.png

# Record screen
adb shell screenrecord /sdcard/recording.mp4
# Press Ctrl+C to stop recording
adb pull /sdcard/recording.mp4
```

### 7. System Control

```bash
# Reboot device
adb reboot

# Reboot to bootloader
adb reboot bootloader

# Reboot to recovery
adb reboot recovery

# Shutdown device
adb shell reboot -p
```

### 8. Logs and Debugging

```bash
# View logcat
adb logcat

# Filter logcat by tag
adb logcat -s TAG_NAME

# Clear logcat
adb logcat -c

# Get device logs
adb bugreport
```

## Scrcpy Integration

### 1. Basic Scrcpy Usage

```bash
# Display device screen
scrcpy

# Display with specific options
scrcpy --video-bit-rate 2M --max-fps 30

# Record screen
scrcpy --record file.mp4

# Mirror without showing window
scrcpy --no-display --record file.mp4
```

### 2. Advanced Scrcpy Options

```bash
# Set video size
scrcpy --video-size 1280x720

# Set bit rate
scrcpy --video-bit-rate 5M

# Set frame rate
scrcpy --max-fps 60

# Enable audio
scrcpy --audio-source=output

# Disable audio
scrcpy --no-audio

# Enable H.264 hardware encoding
scrcpy --encoder h264_mediacodec

# Enable H.265 hardware encoding
scrcpy --encoder hevc_mediacodec
```

### 3. Scrcpy with ADB Forwarding

```bash
# Forward ADB port for scrcpy
adb forward tcp:8888 localabstract:scrcpy

# Use scrcpy with forwarded port
scrcpy --server-address 127.0.0.1:8888
```

## Troubleshooting

### 1. ADB Connection Issues

```bash
# Check if ADB server is running
adb devices

# Restart ADB server
adb kill-server
adb start-server

# Check USB debugging is enabled
adb shell settings get global adb_enabled

# Enable USB debugging via ADB
adb shell settings put global adb_enabled 1
```

### 2. GMSAAS Authentication Issues

```bash
# Re-authenticate
gmsaas auth logout
gmsaas auth login

# Check quota limits
gmsaas quota

# Check account status
gmsaas auth status
```

### 3. Scrcpy Issues

```bash
# Check if scrcpy is installed
which scrcpy

# Reinstall scrcpy
sudo apt remove scrcpy
git clone https://github.com/Genymobile/scrcpy.git
cd scrcpy
./install_release.sh
```

### 4. Docker Permission Issues

```bash
# Run with privileged mode
docker run --privileged ...

# Add necessary devices
docker run --device=/dev/bus/usb ...

# Mount X11 for GUI
docker run -v /tmp/.X11-unix:/tmp/.X11-unix -e DISPLAY=$DISPLAY ...
```

## Advanced Usage

### 1. Automated Testing Script

```bash
#!/bin/bash
# Example script for automated testing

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
```

### 2. Multiple Emulator Management

```bash
# Create multiple emulators
for i in {1..5}; do
  gmsaas instances create \
    --device "Pixel_6_Pro" \
    --api-level 33 \
    --gms \
    --name "emulator-$i"
done

# Start all emulators
for i in {1..5}; do
  gmsaas instances start --name "emulator-$i" &
done

# Connect to all emulators
for i in {1..5}; do
  adb connect $(gmsaas instances adb --name "emulator-$i" | grep -o '[0-9]\+\.[0-9]\+\.[0-9]\+\.[0-9]\+:[0-9]\+')
done
```

### 3. Performance Monitoring

```bash
# Monitor CPU usage
adb shell top -n 1

# Monitor memory usage
adb shell dumpsys meminfo

# Monitor battery
adb shell dumpsys battery

# Monitor network
adb shell dumpsys connectivity
```

### 4. Custom ADB Commands

```bash
# Execute shell command
adb shell "ls -la /sdcard/"

# Execute with root (if available)
adb shell "su -c 'command'"

# Execute in background
adb shell "nohup command &"

# Execute with timeout
timeout 10 adb shell "command"
```

## Environment Variables

The Docker container sets these environment variables:

- `ANDROID_HOME=/opt/android-sdk`
- `ANDROID_SDK_ROOT=/opt/android-sdk`
- `ANDROID_AVD_HOME=/opt/android-avd`
- `PATH` includes Android SDK tools

## Port Mappings

- `8080`: FastAPI web interface
- `8888`: Scrcpy streaming port
- `5555`: ADB default port (forwarded as needed)

## Security Considerations

1. **Authentication**: Always use proper authentication for gmsaas
2. **Network Security**: Use VPN or secure networks when connecting to remote emulators
3. **File Permissions**: Be careful with file operations on device
4. **Root Access**: Avoid using root unless necessary for testing
5. **Data Privacy**: Clear sensitive data after testing

## Performance Tips

1. **Memory**: Allocate sufficient RAM to Docker (8GB+ recommended)
2. **Storage**: Use SSD storage for better performance
3. **Network**: Use wired connection for better streaming performance
4. **Scrcpy**: Use hardware encoding when available
5. **ADB**: Use USB connection when possible for better performance

## Support and Resources

- [GMSAAS Documentation](https://cloud.google.com/android/emulator/docs)
- [ADB Documentation](https://developer.android.com/studio/command-line/adb)
- [Scrcpy Documentation](https://github.com/Genymobile/scrcpy)
- [Android Emulator Documentation](https://developer.android.com/studio/run/emulator) 