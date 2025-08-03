# Minimal GMSAAS ADB Test Container

A minimal Docker container with just gmsaas and ADB for testing connectivity and screen streaming with Android emulators.

## 🚀 Quick Start

```bash
# Build and test the container
./build-and-test.sh
```

## 📦 What's Included

- **ADB (Android Debug Bridge)**: For device communication
- **GMSAAS**: Google Mobile Services Android emulator management
- **Minimal dependencies**: Only what's needed for testing

## 🧪 Testing Connectivity

The container includes a test script that verifies:

1. **ADB Installation**: Checks if ADB is working
2. **GMSAAS Installation**: Verifies gmsaas is available
3. **Emulator Management**: Tests creating/listing instances
4. **ADB Connection**: Connects to running emulators
5. **Screen Capture**: Tests taking screenshots via ADB

## 📋 Manual Testing

```bash
# Enter the container
docker exec -it gmsaas-adb-test bash

# Test ADB
adb version
adb devices

# Test GMSAAS
gmsaas --version
gmsaas auth status
gmsaas instances list

# Create and start an emulator
gmsaas instances create --device "Pixel_6_Pro" --api-level 33 --gms --name "test-emulator"
gmsaas instances start --name "test-emulator"

# Get ADB connection details
gmsaas instances adb --name "test-emulator"

# Connect via ADB
adb connect <IP>:<PORT>

# Test screen capture
adb shell screencap /sdcard/screenshot.png
adb pull /sdcard/screenshot.png
```

## 🎯 Screen Streaming

For screen streaming, you have two options:

### Option 1: Use scrcpy on your host machine
```bash
# Install scrcpy on your host
# macOS: brew install scrcpy
# Ubuntu: sudo apt install scrcpy

# Connect to emulator via ADB
adb connect <IP>:<PORT>

# Stream screen
scrcpy
```

### Option 2: Add scrcpy to the container
If you want scrcpy in the container, modify the Dockerfile to include:

```dockerfile
# Install scrcpy
RUN apt-get update && apt-get install -y scrcpy
```

## 🔧 Container Management

```bash
# Start container
docker run -d --name gmsaas-adb-test --privileged -p 5555:5555 gmsaas-adb-test

# Stop container
docker stop gmsaas-adb-test

# Remove container
docker rm gmsaas-adb-test

# View logs
docker logs gmsaas-adb-test
```

## 📊 Expected Results

When everything works correctly, you should see:

- ✅ ADB version information
- ✅ GMSAAS authentication status
- ✅ Available emulator devices
- ✅ Ability to create/start emulators
- ✅ ADB connection to emulators
- ✅ Screen capture functionality

## 🐛 Troubleshooting

### GMSAAS Authentication
```bash
# Login to your Google account
gmsaas auth login

# Check status
gmsaas auth status
```

### ADB Connection Issues
```bash
# Restart ADB server
adb kill-server
adb start-server

# Check devices
adb devices
```

### Container Issues
```bash
# Check if container is running
docker ps

# View container logs
docker logs gmsaas-adb-test

# Rebuild if needed
docker build -t gmsaas-adb-test .
```

## 📁 Files

- `Dockerfile`: Minimal container definition
- `build-and-test.sh`: Automated build and test script
- `test-connectivity.sh`: Connectivity test script
- `MINIMAL_README.md`: This file

## 🎯 Next Steps

Once you've confirmed connectivity works:

1. **Add scrcpy** to the container for screen streaming
2. **Add your application** to the container
3. **Configure networking** for your specific use case
4. **Add monitoring** and logging as needed

---

This minimal container is perfect for testing if gmsaas and ADB work in your environment before building a more complex solution. 