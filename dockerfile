# Dockerfile for Synthia DNA AI – Foundation
# -------------------------------------------------
# This Dockerfile builds a lightweight Linux container that:
# • Uses Python 3.11 (slim) as the base image
# • Installs the project’s runtime dependencies
# • Installs optional ROCm (AMD GPU) libraries when the host
#   supports GPU passthrough (requires a Linux host with ROCm)
# • Sets up a non‑root user for security
# • Defines a default entrypoint that runs the CLI (`synthia`)

# ---------- Base image ----------
FROM python:3.11-slim AS base

# ---------- Build arguments ----------
# Set to "true" to install ROCm packages (requires a ROCm‑enabled host)
ARG ENABLE_ROCM=false

# ---------- System packages ----------
# Install OS utilities and, optionally, ROCm runtime
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        git \
        curl \
        ca-certificates \
        build-essential \
        && rm -rf /var/lib/apt/lists/*

# Optional ROCm installation (only on Linux hosts with ROCm support)
# The ROCm packages are pulled from the official AMD repository.
# If ENABLE_ROCM is false, this step is skipped.
RUN if [ "$ENABLE_ROCM" = "true" ]; then \
        echo "deb [arch=amd64] http://repo.radeon.com/rocm/apt/5.6/ ubuntu main" > /etc/apt/sources.list.d/rocm.list && \
        apt-key adv --fetch-keys http://repo.radeon.com/rocm/apt/5.6/rocm.gpg.key && \
        apt-get update && \
        apt-get install -y --no-install-recommends rocm-dev rocm-utils && \
        rm -rf /var/lib/apt/lists/*; \
    fi

# ---------- Create a non‑root user ----------
ARG USERNAME=appuser
ARG USER_UID=1000
ARG USER_GID=$USER_UID

RUN groupadd --gid $USER_GID $USERNAME && \
    useradd --uid $USER_UID --gid $USER_GID -m $USERNAME && \
    mkdir -p /app && chown $USERNAME:$USERNAME /app

# ---------- Set work directory ----------
WORKDIR /app

# ---------- Copy project files ----------
# Copy only the files needed for installation to leverage Docker cache.
COPY pyproject.toml requirements.txt requirements-dev.txt ./
COPY foundation/ ./foundation/
COPY scripts/ ./scripts/
COPY configs/ ./configs/
COPY docs/ ./docs/
COPY README.md ./

# ---------- Install Python dependencies ----------
# Install the project in editable mode so that changes to source code are reflected.
RUN pip install --upgrade pip && \
    pip install -e . && \
    # Install development dependencies only if you plan to run tests inside the container
    pip install -r requirements-dev.txt

# ---------- Switch to non‑root user ----------
USER $USERNAME

# ---------- Default command ----------
# The container will start the Synthia CLI; you can override it at runtime.
ENTRYPOINT ["synthia"]
# Example usage:
#   docker run --rm -it -v $(pwd):/app synthia-dna-ai:latest --help