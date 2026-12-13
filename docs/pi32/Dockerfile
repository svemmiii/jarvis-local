FROM python:3.14-slim-trixie
ARG HA_VERSION
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
RUN apt-get update -qq && apt-get install -y --no-install-recommends \
    build-essential libturbojpeg0 libffi-dev libssl-dev libjpeg62-turbo-dev zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*
COPY test-requirements.txt test_requirements.py /build/
RUN python -m pip install --no-cache-dir "homeassistant==${HA_VERSION}" -r /build/test-requirements.txt \
    && python /build/test_requirements.py > /build/ha-deps.txt \
    && python -m pip install --no-cache-dir -r /build/ha-deps.txt \
    && python -c "from homeassistant.const import __version__; assert __version__ == '${HA_VERSION}'" \
    && python -m pip freeze > /build/versions.txt
WORKDIR /src
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1
