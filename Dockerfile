# Multi-stage build for Sadaia AI Agents
FROM python:3.13-slim as base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files
COPY pyproject.toml ./
COPY web_ui/requirements.txt ./web_ui/

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install arcadepy>=1.10.0 google-adk>=1.23.0 litellm>=1.81.1 groq>=0.18.0 && \
    pip install -r web_ui/requirements.txt && \
    pip install requests boto3

# Copy application code
COPY . .

# Expose port for Flask web UI
EXPOSE 5000

# Set default command to run web UI
CMD ["python", "web_ui/app.py"]
