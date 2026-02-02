# Docker Tutorial - Basic Commands and Examples

This repository contains examples to help students learn Docker basics.

## What is Docker?

Docker is a platform for developing, shipping, and running applications in containers. Containers package software with everything it needs to run, making applications portable and consistent across different environments.

## Basic Docker Commands

### 1. Image Commands

```bash
# List all local images
docker images

# Pull an image from Docker Hub
docker pull nginx:latest

# Build an image from a Dockerfile
docker build -t myapp:v1 .

# Remove an image
docker rmi image_name

# Tag an image
docker tag myapp:v1 myapp:latest
```

### 2. Container Commands

```bash
# Run a container
docker run nginx

# Run a container in detached mode (background)
docker run -d nginx

# Run a container with a custom name
docker run --name my-nginx nginx

# Run a container with port mapping
docker run -p 8080:80 nginx

# List running containers
docker ps

# List all containers (including stopped)
docker ps -a

# Stop a container
docker stop container_id

# Start a stopped container
docker start container_id

# Restart a container
docker restart container_id

# Remove a container
docker rm container_id

# Remove a running container (force)
docker rm -f container_id
```

### 3. Container Interaction Commands

```bash
# Execute a command in a running container
docker exec -it container_id bash

# View container logs
docker logs container_id

# Follow container logs in real-time
docker logs -f container_id

# Inspect container details
docker inspect container_id

# View container resource usage
docker stats
```

### 4. Volume Commands

```bash
# Create a volume
docker volume create my-volume

# List volumes
docker volume ls

# Inspect a volume
docker volume inspect my-volume

# Remove a volume
docker volume rm my-volume

# Run container with volume
docker run -v my-volume:/data nginx
```

### 5. Network Commands

```bash
# List networks
docker network ls

# Create a network
docker network create my-network

# Connect a container to a network
docker network connect my-network container_id

# Disconnect a container from a network
docker network disconnect my-network container_id
```

### 6. Cleanup Commands

```bash
# Remove all stopped containers
docker container prune

# Remove all unused images
docker image prune

# Remove all unused volumes
docker volume prune

# Remove all unused networks
docker network prune

# Remove everything (containers, images, volumes, networks)
docker system prune -a
```

## Examples in This Repository

1. **example-1-simple-python/** - Basic Python application with Dockerfile
2. **example-2-nodejs/** - Node.js web application with Dockerfile
3. **example-3-multi-stage/** - Multi-stage build example
4. **example-4-docker-compose/** - Docker Compose example with multiple services
5. **example-5-volumes/** - Volume mounting example
6. **example-6-environment/** - Environment variables example

## Getting Started

1. Install Docker Desktop from [docker.com](https://www.docker.com/)
2. Clone this repository
3. Navigate to any example folder
4. Follow the instructions in each example's README

## Quick Start Example

```bash
# Navigate to the simple Python example
cd example-1-simple-python

# Build the Docker image
docker build -t python-hello .

# Run the container
docker run python-hello

# Run with interactive mode
docker run -it python-hello
```

## Additional Resources

- [Official Docker Documentation](https://docs.docker.com/)
- [Docker Hub](https://hub.docker.com/)
- [Docker Cheat Sheet](https://docs.docker.com/get-started/docker_cheatsheet.pdf)

