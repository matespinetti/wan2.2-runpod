#!/bin/bash

# Wan 2.2 T2V RunPod Deployment Script
# This script helps build and push the Docker image

set -e

echo "================================================"
echo "Wan 2.2 Text-to-Video RunPod Deployment"
echo "================================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Get Docker Hub username
read -p "Enter your Docker Hub username: " DOCKER_USERNAME

if [ -z "$DOCKER_USERNAME" ]; then
    echo "❌ Error: Docker Hub username cannot be empty"
    exit 1
fi

IMAGE_NAME="$DOCKER_USERNAME/wan2.2-t2v"
TAG="latest"
FULL_IMAGE="$IMAGE_NAME:$TAG"

echo ""
echo "📦 Building Docker image: $FULL_IMAGE"
echo ""
echo "⚡ This build will take 5-10 minutes"
echo "Note: The model is NOT included in the Docker image."
echo "It will be loaded from your RunPod network volume at runtime."
echo ""
echo "⚠️  Make sure you've set up your network volume first!"
echo "See NETWORK_VOLUME_SETUP.md for instructions."
echo ""
read -p "Continue? (y/n): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Build cancelled."
    exit 0
fi

echo ""
echo "🔨 Starting build..."
echo ""

# Build the image
docker build -t "$FULL_IMAGE" . || {
    echo "❌ Build failed!"
    exit 1
}

echo ""
echo "✅ Build completed successfully!"
echo ""
echo "Image: $FULL_IMAGE"
echo ""

# Ask if user wants to push
read -p "Push to Docker Hub? (y/n): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "🚀 Pushing to Docker Hub..."
    echo ""
    
    # Check if logged in
    if ! docker info 2>/dev/null | grep -q "Username"; then
        echo "Please log in to Docker Hub:"
        docker login || {
            echo "❌ Login failed!"
            exit 1
        }
    fi
    
    docker push "$FULL_IMAGE" || {
        echo "❌ Push failed!"
        exit 1
    }
    
    echo ""
    echo "✅ Successfully pushed to Docker Hub!"
    echo ""
fi

echo ""
echo "================================================"
echo "✅ Deployment artifacts ready!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Go to https://www.runpod.io/console/serverless"
echo "2. Click 'New Endpoint'"
echo "3. Click 'Import from Docker Registry'"
echo "4. Enter: docker.io/$FULL_IMAGE"
echo "5. Select A100 80GB or H100 GPUs"
echo "6. Set execution timeout to 600+ seconds"
echo ""
echo "Your Docker image: docker.io/$FULL_IMAGE"
echo ""
