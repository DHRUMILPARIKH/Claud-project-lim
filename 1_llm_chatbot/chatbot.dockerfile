FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for requests library
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY chatbot.py .
COPY .env.example .env

# Set environment variables (can be overridden in docker-compose)
ENV PYTHONUNBUFFERED=1
ENV OLLAMA_API_URL=http://ollama:11434
ENV OLLAMA_MODEL=mistral

# Run chatbot
CMD ["python", "chatbot.py"]
