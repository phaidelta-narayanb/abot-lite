##### Stage 'base' - Base image #####
FROM python:3.12-slim AS base

# Update Ubuntu repos and install required dependencies
RUN apt-get update -y && \
    apt-get install -y openssl && \
    python3 -m pip install --upgrade pip

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

##### Stage 'builder' - Build wheel #####
FROM base AS builder

LABEL maintainer="Narayan Bandodker <narayan.b@phaidelta.com>"

# Create directory for build artifacts
RUN mkdir -p /build

# Copy source code
WORKDIR /app/src
COPY . .

# Create a blank Readme file for build
RUN touch README.md

# Build package wheels
RUN uv build --wheel --all-packages -o /build/dist/

##### Stage 'server_base' - Build application #####
FROM base AS server_base

LABEL maintainer="Narayan Bandodker <narayan.b@phaidelta.com>"

# Install dumb-init
RUN apt-get install -y dumb-init

WORKDIR /app

# Copy build files from previous stage
COPY --from=builder /build .

# Copy entrypoint script
COPY ./docker-scripts/entrypoint.sh ./docker-scripts/dependencies.sh ./
RUN chmod +x ./entrypoint.sh ./dependencies.sh

ENTRYPOINT ["./entrypoint.sh"]


##### Target 'abot_webapp' - Build application #####
FROM server_base AS abot_webapp

RUN echo "abot-webapp" > ./requirements.txt

# Copy streamlit_app.py entrypoint script for the Streamlit server to execute
COPY ./packages/abot-webapp/streamlit_app.py .

ENTRYPOINT ["./entrypoint.sh", "streamlit", "run", "streamlit_app.py"]


##### Target 'abot_server' - Build application #####
FROM server_base AS abot_server

RUN echo "abot-server" > ./requirements.txt

ENTRYPOINT ["./entrypoint.sh", "uvicorn", "--factory", "abot_server:app"]
