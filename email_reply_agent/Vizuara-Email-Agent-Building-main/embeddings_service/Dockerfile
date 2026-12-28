# Use official Python 3.12 slim image as the base image
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Copy dependency file first for better Docker layer caching
## Since we are in out laptop's current working directory, we can copy the requirements.txt file
## from the current directory to the working directory in the container. "." means inside the docker image
COPY requirements.txt .

# Install Python dependencies
## --no-cache-dir means Do not save pip's downloaded package cache
## the -r means "read from a requirements file".
## It tells pip:
## "Don't install a single package name. Instead, read the list of packages from this file and install everything listed there."
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Document that the application runs on port 8000
EXPOSE 8000

# Start FastAPI application using Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]