FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy server code
COPY main.py .

# Hugging Face exposes port 7860 by default
EXPOSE 7860

# Let our python script know it's running in the cloud
ENV PORT=7860
ENV HOSTED=true

# Start the server
CMD ["python", "main.py"]
