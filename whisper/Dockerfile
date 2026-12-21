# Base image updated by Renovate, update versionCompatibility on Debian base bump
ARG BUILD_FROM=ghcr.io/home-assistant/base-debian:trixie-2026.11.1@sha256:a7e1db1748f4b3c2d5c01d680f5f85ab32bfd3a0d320d1a9647e6a74e049ed9e
FROM ${BUILD_FROM}

# Install Whisper
WORKDIR /usr/src
ARG \
    WYOMING_WHISPER_VERSION=3.13.0 \
    WYOMING_VERSION=1.12.0
# Pins within wyoming-faster-whisper's own requirements. Its extras are installed
# below, so pip fails the build on a pin outside them. TORCH_VERSION must match
# the torch== pin in its Dockerfile, which its requirements cannot express.
ARG \
    TRANSFORMERS_VERSION=5.23.0 \
    ONNX_ASR_VERSION=0.13.0 \
    FUNASR_VERSION=1.4.30 \
    ONNXRUNTIME_VERSION=1.32.0 \
    FASTER_WHISPER_VERSION=1.2.1 \
    CTRANSLATE2_VERSION=4.9.4 \
    SHERPA_ONNX_VERSION=2.0.4 \
    TORCH_VERSION=2.15.0

RUN \
    apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        libgomp1 \
        netcat-traditional \
        python3 \
        python3-dev \
        python3-pip \
        python3-venv \
    \
    && python3 -m venv .venv \
    && .venv/bin/pip3 install --no-cache-dir -U \
        setuptools \
        wheel \
    \
    # CPU-only torch first, so the transformers extra finds it installed rather
    # than pulling the much larger CUDA build from PyPI
    && .venv/bin/pip3 install --no-cache-dir \
        --index-url 'https://download.pytorch.org/whl/cpu' \
        "torch==${TORCH_VERSION}" \
    \
    # Every extra the app uses, so pip checks the pins against them. torch is
    # listed again so that a conflicting requirement fails here instead of
    # replacing the CPU build.
    && .venv/bin/pip3 install --no-cache-dir \
        "wyoming[zeroconf]==${WYOMING_VERSION}" \
        "wyoming-faster-whisper[sherpa,transformers,onnx-asr,qwen3-asr,funasr,zeroconf] @ https://github.com/rhasspy/wyoming-faster-whisper/archive/refs/tags/v${WYOMING_WHISPER_VERSION}.tar.gz" \
        "torch==${TORCH_VERSION}" \
        "transformers==${TRANSFORMERS_VERSION}" \
        "onnx-asr[cpu,hub]==${ONNX_ASR_VERSION}" \
        "funasr[knf]==${FUNASR_VERSION}" \
        "onnxruntime==${ONNXRUNTIME_VERSION}" \
        "faster-whisper==${FASTER_WHISPER_VERSION}" \
        "ctranslate2==${CTRANSLATE2_VERSION}" \
        "sherpa-onnx==${SHERPA_ONNX_VERSION}" \
    && .venv/bin/pip3 check \
    \
    && apt-get purge -y --auto-remove \
        build-essential \
        python3-dev \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/usr/src/.venv/bin:$PATH"

# Fail the build if a backend no longer loads with these versions
COPY check_backends.py /tmp/
RUN python3 -I /tmp/check_backends.py \
    && rm /tmp/check_backends.py

ENV ORT_DISABLE_TELEMETRY=1
WORKDIR /
COPY rootfs /

HEALTHCHECK --start-period=10m --start-interval=5s --interval=30s \
    CMD echo '{ "type": "describe" }' \
        | nc -w 1 localhost 10300 \
        | grep -q "faster-whisper" \
        || exit 1

LABEL \
    org.opencontainers.image.title="Home Assistant App: Whisper" \
    org.opencontainers.image.description="Speech-to-text with Whisper" \
    org.opencontainers.image.source="https://github.com/home-assistant/app-whisper" \
    org.opencontainers.image.licenses="Apache License 2.0"
