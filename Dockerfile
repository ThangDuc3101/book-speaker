# Base image
FROM python:3.10-slim

# Install system dependencies (FFmpeg is critical)
# --no-install-recommends to keep image small
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first (networking caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Environment variables
ENV PYTHONUNBUFFERED=1

# Run the application
# TUI applications need a TTY, so run with: docker run -it ...
CMD ["python", "main.py"]
