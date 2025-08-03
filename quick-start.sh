#!/bin/bash

# Quick Start Script for GMSAAS ADB Scrcpy Docker Container
# This script helps you build and run the Docker container with all necessary components

set -e

echo "🚀 GMSAAS ADB Scrcpy Quick Start"
echo "=================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p data logs

# Build the Docker image
echo "🔨 Building Docker image (this may take 15-30 minutes)..."
docker build -t gmsaas-adb-scrcpy .

if [ $? -eq 0 ]; then
    echo "✅ Docker image built successfully!"
else
    echo "❌ Failed to build Docker image. Please check the error messages above."
    exit 1
fi

# Function to run container
run_container() {
    local mode=$1
    
    if [ "$mode" = "gui" ]; then
        echo "🖥️  Starting container with GUI support..."
        docker run -it --rm \
            --privileged \
            --device=/dev/bus/usb \
            -p 8080:8080 \
            -p 8888:8888 \
            -v /tmp/.X11-unix:/tmp/.X11-unix \
            -v $(pwd)/data:/app/data \
            -v $(pwd)/logs:/app/logs \
            -e DISPLAY=$DISPLAY \
            gmsaas-adb-scrcpy
    else
        echo "🖥️  Starting container in headless mode..."
        docker run -it --rm \
            --privileged \
            --device=/dev/bus/usb \
            -p 8080:8080 \
            -p 8888:8888 \
            -v $(pwd)/data:/app/data \
            -v $(pwd)/logs:/app/logs \
            gmsaas-adb-scrcpy
    fi
}

# Function to run with docker-compose
run_compose() {
    echo "🐳 Starting with docker-compose..."
    docker-compose up --build
}

# Ask user for run mode
echo ""
echo "Choose how to run the container:"
echo "1) Docker run with GUI support"
echo "2) Docker run headless mode"
echo "3) Docker-compose (recommended)"
echo "4) Exit"
echo ""
read -p "Enter your choice (1-4): " choice

case $choice in
    1)
        run_container "gui"
        ;;
    2)
        run_container "headless"
        ;;
    3)
        run_compose
        ;;
    4)
        echo "👋 Goodbye!"
        exit 0
        ;;
    *)
        echo "❌ Invalid choice. Exiting."
        exit 1
        ;;
esac 