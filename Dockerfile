FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Expose port for Hugging Face Spaces (optional API server)
EXPOSE 7860

# Default: run baseline (override with docker run ... python baseline.py)
CMD ["python", "baseline.py"]
