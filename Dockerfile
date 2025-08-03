# Minimal Docker container with gmsaas and ADB
FROM ubuntu:22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV ANDROID_HOME=/opt/android-sdk
ENV ANDROID_SDK_ROOT=/opt/android-sdk
ENV PATH=$PATH:$ANDROID_HOME/platform-tools

# Install minimal dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    android-tools-adb \
    curl \
    wget \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Install gmsaas
RUN pip3 install gmsaas

# Set up minimal Android SDK (just platform-tools for ADB)
RUN mkdir -p $ANDROID_HOME/platform-tools && \
    cd $ANDROID_HOME/platform-tools && \
    wget -q https://dl.google.com/android/repository/platform-tools-latest-linux.zip && \
    unzip platform-tools-latest-linux.zip && \
    rm platform-tools-latest-linux.zip

# Set working directory
WORKDIR /app

# Create a non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Expose ADB port
EXPOSE 5555

# Keep container running
CMD ["tail", "-f", "/dev/null"] 