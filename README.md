# GMSAAS ADB Scrcpy Docker Container

A comprehensive Docker container that includes ADB (Android Debug Bridge), scrcpy, and gmsaas for managing Google Mobile Services Android emulators.

## 🚀 Features

- **ADB (Android Debug Bridge)**: Full ADB support for device communication
- **Scrcpy**: Screen mirroring and control for Android devices
- **GMSAAS**: Google Mobile Services Android emulator management
- **FastAPI Web Interface**: Web-based control interface
- **WebRTC Support**: Real-time video streaming capabilities
- **Docker Compose**: Easy deployment and management

## 📋 Prerequisites

- Docker installed on your system
- At least 8GB RAM available for Docker
- 20GB free disk space
- Internet connection for downloading Android SDK components
- (Optional) X11 forwarding for GUI support

## 🛠️ Quick Start

### Option 1: Using the Quick Start Script (Recommended)

```bash
# Navigate to the project directory
cd fastapi_webrtc_2

# Run the quick start script
./quick-start.sh
```

The script will:
1. Check Docker installation
2. Build the Docker image
3. Offer you options to run the container

### Option 2: Manual Docker Commands

```bash
# Build the Docker image
docker build -t gmsaas-adb-scrcpy .

# Run with GUI support
docker run -it --rm \
  --privileged \
  --device=/dev/bus/usb \
  -p 8080:8080 \
  -p 8888:8888 \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -e DISPLAY=$DISPLAY \
  gmsaas-adb-scrcpy

# Run in headless mode
docker run -it --rm \
  --privileged \
  --device=/dev/bus/usb \
  -p 8080:8080 \
  -p 8888:8888 \
  gmsaas-adb-scrcpy
```

### Option 3: Using Docker Compose

```bash
# Start all services
docker-compose up --build

# Start in background
docker-compose up -d --build

# Stop services
docker-compose down
```

## 📖 Documentation

For detailed instructions on using ADB, scrcpy, and gmsaas, see the comprehensive manual:

**[GMSAAS ADB Manual](GMSAAS_ADB_MANUAL.md)**

The manual includes:
- Complete ADB command reference
- GMSAAS emulator management
- Scrcpy configuration options
- Troubleshooting guide
- Advanced usage examples

## 🌐 Web Interface

Once the container is running, you can access:

- **FastAPI Web Interface**: http://localhost:8080
- **API Documentation**: http://localhost:8080/docs
- **Scrcpy Stream**: Available on port 8888

## 🔧 Configuration

### Environment Variables

The container uses these environment variables:

```bash
ANDROID_HOME=/opt/android-sdk
ANDROID_SDK_ROOT=/opt/android-sdk
ANDROID_AVD_HOME=/opt/android-avd
DISPLAY=$DISPLAY  # For GUI support
```

### Port Mappings

- `8080`: FastAPI web interface
- `8888`: Scrcpy streaming port
- `5555`: ADB port (forwarded as needed)

### Volumes

- `/tmp/.X11-unix`: X11 socket for GUI support
- `./data:/app/data`: Persistent data storage
- `./logs:/app/logs`: Application logs

## 🐛 Troubleshooting

### Common Issues

1. **Docker Permission Denied**
   ```bash
   # Add your user to docker group
   sudo usermod -aG docker $USER
   # Log out and back in
   ```

2. **X11 Forwarding Issues**
   ```bash
   # Allow X11 connections
   xhost +local:docker
   ```

3. **ADB Connection Issues**
   ```bash
   # Inside container
   adb kill-server
   adb start-server
   ```

4. **GMSAAS Authentication**
   ```bash
   # Inside container
   gmsaas auth login
   ```

### Health Checks

The container includes health checks:

```bash
# Check container health
docker ps

# View container logs
docker logs gmsaas-adb-scrcpy

# Execute commands in container
docker exec -it gmsaas-adb-scrcpy bash
```

## 📁 Project Structure

```
fastapi_webrtc_2/
├── Dockerfile                 # Docker image definition
├── docker-compose.yml         # Docker Compose configuration
├── requirements.txt           # Python dependencies
├── webcam_fastapi.py         # FastAPI application
├── quick-start.sh            # Quick start script
├── GMSAAS_ADB_MANUAL.md     # Comprehensive manual
├── README.md                 # This file
├── data/                     # Persistent data (created by script)
└── logs/                     # Application logs (created by script)
```

## 🔒 Security Considerations

1. **Authentication**: Always use proper authentication for gmsaas
2. **Network Security**: Use VPN or secure networks when connecting to remote emulators
3. **File Permissions**: Be careful with file operations on device
4. **Root Access**: Avoid using root unless necessary for testing
5. **Data Privacy**: Clear sensitive data after testing

## 🚀 Performance Tips

1. **Memory**: Allocate sufficient RAM to Docker (8GB+ recommended)
2. **Storage**: Use SSD storage for better performance
3. **Network**: Use wired connection for better streaming performance
4. **Scrcpy**: Use hardware encoding when available
5. **ADB**: Use USB connection when possible for better performance

## 📚 Resources

- [GMSAAS Documentation](https://cloud.google.com/android/emulator/docs)
- [ADB Documentation](https://developer.android.com/studio/command-line/adb)
- [Scrcpy Documentation](https://github.com/Genymobile/scrcpy)
- [Android Emulator Documentation](https://developer.android.com/studio/run/emulator)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter issues:

1. Check the [Troubleshooting](#troubleshooting) section
2. Review the [GMSAAS ADB Manual](GMSAAS_ADB_MANUAL.md)
3. Check the container logs: `docker logs gmsaas-adb-scrcpy`
4. Open an issue with detailed error information

---

**Note**: This container is designed for development and testing purposes. For production use, ensure proper security measures are in place. 