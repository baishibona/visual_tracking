# =============================================================================
# SECTION 1: BASE IMAGE
# =============================================================================
# Using official ROS2 Humble image as base. This provides:
# - Ubuntu 22.04 (Jammy)
# - ROS2 Humble core packages pre-installed
# - Proper ROS2 environment setup
FROM ros:humble

LABEL maintainer="iServe"
LABEL description="VINS-Fusion tracking system with Orbbec and RealSense camera support"

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# =============================================================================
# SECTION 2: SYSTEM DEPENDENCIES
# =============================================================================
# All apt packages in a single layer to reduce image size
RUN apt-get update && apt-get install -y \
    # -- Build Tools --
    # Required for compiling C/C++ packages from source
    git \
    wget \
    cmake \
    build-essential \
    # -- Python/ROS2 Build Tools --
    # colcon: ROS2 build system
    python3-pip \
    python3-colcon-common-extensions \
    # -- ROS2 Packages --
    # cv-bridge: Converts between ROS images and OpenCV
    # image-transport: Efficient image publishing/subscribing
    # image-publisher: Required by Orbbec camera for image publishing
    # camera-info-manager: Handles camera calibration data
    # diagnostic-updater: Reports hardware status
    # foxglove-bridge: WebSocket bridge for Foxglove Studio visualization
    ros-humble-cv-bridge \
    ros-humble-image-transport \
    ros-humble-image-publisher \
    ros-humble-camera-info-manager \
    ros-humble-diagnostic-updater \
    ros-humble-foxglove-bridge \
    # -- Orbbec SDK Dependencies --
    # JSON library for config parsing
    # APR utilities for cross-platform support
    # libdw/libelf for stack trace debugging (used by backward_ros)
    nlohmann-json3-dev \
    libaprutil1-dev \
    libdw-dev \
    libelf-dev \
    # -- RealSense Dependencies --
    # Intel RealSense SDK and ROS2 wrapper
    ros-humble-librealsense2* \
    ros-humble-realsense2-* \
    # -- VINS-Fusion Dependencies --
    # gflags/glog: Google's command-line flags and logging
    # ATLAS: Optimized linear algebra library
    # SuiteSparse: Sparse matrix solvers (used by Ceres)
    libgflags-dev \
    libgoogle-glog-dev \
    libatlas-base-dev \
    libsuitesparse-dev \
    # -- Boost Libraries --
    # Required by VINS camera_models package for file I/O and utilities
    libboost-dev \
    libboost-filesystem-dev \
    libboost-program-options-dev \
    libboost-system-dev \
    && rm -rf /var/lib/apt/lists/*

# =============================================================================
# SECTION 3: CERES SOLVER (Built from Source)
# =============================================================================
# Ceres Solver: Non-linear least squares optimization library
# Required by VINS-Fusion for:
# - Bundle adjustment (optimizing camera poses and 3D points)
# - IMU pre-integration optimization
# - Loop closure optimization
# Must build from source as Ubuntu packages are outdated
WORKDIR /tmp
RUN wget http://ceres-solver.org/ceres-solver-2.1.0.tar.gz && \
    tar -xzf ceres-solver-2.1.0.tar.gz && \
    cd ceres-solver-2.1.0 && \
    mkdir build && cd build && \
    cmake .. -DBUILD_TESTING=OFF -DBUILD_EXAMPLES=OFF -DBUILD_BENCHMARKS=OFF && \
    make -j$(nproc) && \
    make install && \
    rm -rf /tmp/ceres-solver-2.1.0*

# =============================================================================
# SECTION 4: ROS2 WORKSPACE SETUP
# =============================================================================
RUN mkdir -p /ros2_ws/src
WORKDIR /ros2_ws

# -- Clone External Dependencies (shallow clone to save space) --
# backward_ros: Pretty stack traces for debugging crashes (required by Orbbec SDK)
RUN git clone --depth 1 https://github.com/pal-robotics/backward_ros.git src/backward_ros

# OrbbecSDK_ROS2: Official ROS2 wrapper for Orbbec depth cameras
RUN git clone --depth 1 https://github.com/orbbec/OrbbecSDK_ROS2.git src/OrbbecSDK_ROS2

# -- Copy Local Packages --
# VINS-Fusion-ROS2: Visual-Inertial SLAM system (customized version)
COPY ros2_packages/VINS-Fusion-ROS2 src/VINS-Fusion-ROS2

# visualtracking: Launch files and configs for Orbbec/RealSense + VINS integration
COPY ros2_packages/visualtracking src/visualtracking

# =============================================================================
# SECTION 5: BUILD ROS2 PACKAGES
# =============================================================================
# Build in dependency order to ensure proper linking

# Step 1: Build backward_ros (no dependencies, needed by orbbec_camera)
RUN . /opt/ros/humble/setup.sh && \
    colcon build --packages-select backward_ros \
                 --cmake-args -DCMAKE_BUILD_TYPE=Release

# Step 2: Build Orbbec camera packages (depends on backward_ros)
RUN . /opt/ros/humble/setup.sh && \
    . install/setup.sh && \
    colcon build --packages-select orbbec_camera_msgs orbbec_camera \
                 --cmake-args -DCMAKE_BUILD_TYPE=Release

# Step 3: Build VINS-Fusion packages (depends on Ceres, Boost, ROS2 msgs)
RUN . /opt/ros/humble/setup.sh && \
    . install/setup.sh && \
    colcon build --packages-select camera_models loop_fusion vins visualtracking \
                 --cmake-args -DCMAKE_BUILD_TYPE=Release

# Step 4: Clean up build artifacts to reduce image size
# Only install/ directory is needed at runtime
RUN rm -rf /ros2_ws/build /ros2_ws/log /ros2_ws/src

# =============================================================================
# SECTION 6: ENTRYPOINT SCRIPT
# =============================================================================
# Creates startup script that:
# 1. Sources ROS2 environment
# 2. Launches Foxglove bridge for remote visualization
# 3. Starts VINS-Fusion with Orbbec camera
# 4. Toggles IR streams (workaround for Orbbec camera initialization issue)
COPY <<'EOF' /ros_entrypoint.sh
#!/bin/bash
set -e

source /opt/ros/humble/setup.bash
source /ros2_ws/install/setup.bash

if [ $# -eq 0 ]; then
    echo "Starting Foxglove Bridge on port 8765..."
    ros2 run foxglove_bridge foxglove_bridge --ros-args -p port:=8765 &

    echo "Starting VINS-Fusion with Orbbec camera..."
    ros2 launch visualtracking vins_orbbec.launch.py &
    LAUNCH_PID=$!

    # Workaround: Toggle IR streams to initialize data flow
    echo "Waiting for camera to initialize..."
    sleep 8
    ros2 service call /camera/toggle_left_ir std_srvs/srv/SetBool "{data: false}" >/dev/null 2>&1
    sleep 0.5
    ros2 service call /camera/toggle_left_ir std_srvs/srv/SetBool "{data: true}" >/dev/null 2>&1
    ros2 service call /camera/toggle_right_ir std_srvs/srv/SetBool "{data: false}" >/dev/null 2>&1
    sleep 0.5
    ros2 service call /camera/toggle_right_ir std_srvs/srv/SetBool "{data: true}" >/dev/null 2>&1
    echo "IR streams activated"

    wait $LAUNCH_PID
else
    exec "$@"
fi
EOF
RUN chmod +x /ros_entrypoint.sh

ENTRYPOINT ["/ros_entrypoint.sh"]
CMD []
