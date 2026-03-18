# Docker Setup Guide for Ollama Chatbot

## Overview

This guide explains how to run the AI Bookstore Assistant chatbot using Docker with Ollama (a local LLM service). This setup uses two containers:
- **ollama**: Runs the Ollama service with Mistral 7B model
- **chatbot**: Runs the Python chatbot application

## Prerequisites

### Required
- **Docker Desktop**: [Download](https://www.docker.com/products/docker-desktop/)
- **Git** (optional, for cloning the repo)
- **4GB+ free disk space** (for Mistral model download)

### Optional (for GPU acceleration)
- **NVIDIA GPU** with CUDA support
- **NVIDIA Container Toolkit**: [Installation Guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)

## Quick Start

### 1. Verify Docker is Running
```bash
docker --version
docker run hello-world
```

### 2. Build and Start Services
Navigate to the project root directory and run:

```bash
# Build and start all services in background
docker-compose up -d

# View status
docker-compose ps

# Check logs
docker-compose logs -f
```

### 3. Run the Chatbot

**Option A: Interactive mode (recommended for testing)**
```bash
# This downloads the Mistral model (~4GB) on first run
docker-compose exec chatbot python chatbot.py
```

**Option B: View full logs**
```bash
docker-compose logs -f chatbot
```

### 4. Stop Services
```bash
docker-compose down
```

---

## Detailed Commands

### Build Images
```bash
# Build both services
docker-compose build

# Build specific service
docker-compose build ollama
docker-compose build chatbot

# Force rebuild (ignore cache)
docker-compose build --no-cache
```

### Start Services
```bash
# Start in background (detached mode)
docker-compose up -d

# Start in foreground (see logs in terminal)
docker-compose up

# Start specific service
docker-compose up -d ollama
docker-compose up chatbot
```

### View Logs
```bash
# View all logs
docker-compose logs

# View specific service
docker-compose logs chatbot
docker-compose logs ollama

# Follow logs (tail -f)
docker-compose logs -f

# Last 50 lines
docker-compose logs --tail=50
```

### Execute Commands
```bash
# Run chatbot interactively
docker-compose exec chatbot python chatbot.py

# Run bash shell in chatbot container
docker-compose exec chatbot bash

# Run bash shell in ollama container
docker-compose exec ollama bash

# Run one-off command
docker-compose exec chatbot python -c "import requests; print(requests.__version__)"
```

### Check Service Status
```bash
# List running containers
docker-compose ps

# Show details
docker-compose ps -a

# Check health
docker exec ollama-service curl http://localhost:11434/api/tags
```

### Clean Up
```bash
# Stop containers
docker-compose stop

# Stop and remove containers
docker-compose down

# Remove everything including volumes (downloaded models)
docker-compose down -v

# Remove dangling images
docker image prune
```

---

## Troubleshooting

### Problem: "Cannot connect to Ollama"
```
Error: Cannot connect to Ollama at http://ollama:11434
```

**Solution:**
```bash
# Check if ollama service is running
docker-compose ps

# Check ollama logs
docker-compose logs ollama

# Restart services
docker-compose down
docker-compose up -d
```

### Problem: Model download takes too long / stuck
```bash
# The first `docker-compose up` downloads Mistral (~4GB)
# This is normal and can take 5-15 minutes depending on your internet speed

# Monitor progress with:
docker-compose logs -f ollama

# Wait for "Listening on 127.0.0.1:11434" message
```

### Problem: GPU not being used
```
# Verify NVIDIA runtime is installed
docker run --rm --runtime=nvidia nvidia/cuda:11.8.0-runtime-ubuntu22.04 nvidia-smi

# If error occurs, install NVIDIA Container Toolkit:
# - Windows: Docker Desktop Settings → Resources → GPU
# - Linux: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/
```

### Problem: Out of memory
```bash
# Check available resources
docker stats

# Reduce model size: Use 'neural-chat' (3.8GB) instead of 'mistral' (7.3GB)
# Edit docker-compose.yml and change OLLAMA_MODEL=neural-chat

# Or increase Docker memory allocation:
# Docker Desktop → Preferences/Settings → Resources → Memory
```

### Problem: Port 11434 already in use
```bash
# Find process using port
netstat -tulpn | grep 11434  # Linux
netstat -ano | findstr :11434  # Windows

# Either stop that process or change port in docker-compose.yml
# Change: ports - "11434:11434" to "11435:11434"
# Then update OLLAMA_API_URL=http://ollama:11435
```

### Problem: Container crashes on start
```bash
# Check error logs
docker-compose logs chatbot

# Common causes:
# 1. Ollama not ready (wait for health check)
# 2. Connection refused (Ollama service not running)
# 3. Missing .env file
```

---

## Custom Configuration

### Change Model
Edit `1_llm_chatbot/.env.example` or `docker-compose.yml`:

```yaml
# In docker-compose.yml
environment:
  - OLLAMA_MODEL=neural-chat  # Options: mistral, neural-chat, orca-mini, llama2
```

Available models:
- `mistral` (7.3GB) - Default, good balance of quality and speed
- `neural-chat` (3.8GB) - Smaller, faster, adequate quality
- `orca-mini` (1.8GB) - Very small, faster inference
- `llama2` (3.8GB) - Alternative, decent quality

### Change Temperature (Creativity)
Edit `1_llm_chatbot/chatbot.py` line 91:
```python
"temperature": 0.7,  # Range: 0.0 (deterministic) to 1.0 (creative)
```

### Increase GPU Memory
Edit `docker-compose.yml`:
```yaml
ollama:
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
```

---

## Performance Tips

### Optimize Startup Time
```bash
# Ollama downloads model on first run (this is one-time)
# Subsequent runs will use cached model from volume

# Check downloaded models:
docker-compose exec ollama ollama list
```

### Check Resource Usage
```bash
# Real-time resource monitoring
docker stats

# Or specific container:
docker stats ollama-service
```

### Speed Up Model Download
- Use a wired internet connection (faster than WiFi)
- Ensure sufficient free disk space (at least 10GB)
- Close other bandwidth-intensive applications

---

## Advanced Debugging

### Shell into containers
```bash
# Access ollama container
docker-compose exec ollama bash

# Access chatbot container
docker-compose exec chatbot bash

# Inside container, check Ollama API:
curl http://ollama:11434/api/tags
```

### View detailed logs
```bash
# All output from service startup
docker-compose logs --no-log-prefix

# With timestamps
docker-compose logs --timestamps

# Events
docker events
```

### Inspect Docker images
```bash
# List images
docker images

# Image details
docker inspect <image_id>

# Image size
docker images --format "table {{.Repository}}\\t{{.Size}}"
```

---

## Production Deployment

For production use, consider:

1. **Use named volumes** instead of local volumes for better migration
2. **Set resource limits** in docker-compose.yml
3. **Use environment-specific .env files**
4. **Add restart policies**: `restart_policy: always`
5. **Use Alpine Linux images** for smaller footprint
6. **Add authentication** for Ollama API (if exposed)
7. **Monitor with tools** like Prometheus, Grafana, or DataDog

Example production config:
```yaml
ollama:
  restart_policy: always
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 8G
```

---

## Support & Resources

- **Ollama Documentation**: https://github.com/ollama/ollama
- **Docker Documentation**: https://docs.docker.com
- **Available Models**: `ollama list` or https://ollama.ai/library

---

## Uninstallation

```bash
# Stop and remove containers
docker-compose down -v

# Remove images
docker rmi ollama/ollama:latest
docker rmi python:3.11-slim
docker rmi chatbot-app ollama-service

# Or remove all unused Docker resources
docker system prune -a
```
