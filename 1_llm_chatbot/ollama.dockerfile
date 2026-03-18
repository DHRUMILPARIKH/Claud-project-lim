FROM ollama/ollama:latest

# Expose Ollama API port
EXPOSE 11434

# Ollama will be available at http://ollama:11434
# Models are persisted in /root/.ollama volume
CMD ["serve"]
