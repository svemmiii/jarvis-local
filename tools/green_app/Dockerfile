FROM python:3.14-slim-trixie AS prepare
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1
RUN apt-get update -qq && apt-get install -y --no-install-recommends \
    build-essential libturbojpeg0 libffi-dev libssl-dev libjpeg62-turbo-dev zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*
COPY rootfs/src/tools/test_requirements.py /build/requirements.py
RUN python -m venv /opt/lab && /opt/lab/bin/python -m pip install "homeassistant==@HA@" \
    && /opt/lab/bin/python /build/requirements.py > /build/ha-deps.txt \
    && /opt/lab/bin/python -m pip install "homeassistant==@HA@" -r /build/ha-deps.txt \
        "pytest==9.2.0" "pytest-asyncio==1.5.0" "pytest-cov==7.1.0" \
    && /opt/lab/bin/python -m pip check

FROM python:3.14-slim-trixie
RUN apt-get update -qq && apt-get install -y --no-install-recommends \
    libturbojpeg0 libjpeg62-turbo zlib1g libatomic1 libstdc++6 libffi8 libssl3t64 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=prepare /opt/lab /opt/lab
COPY rootfs/ /
WORKDIR /src
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
RUN /opt/lab/bin/python -c "from homeassistant.const import __version__; import av, pytest; assert __version__ == '@HA@'" \
    && /opt/lab/bin/python -m pip freeze > /opt/versions.txt \
    && /opt/lab/bin/python tools/check_green.py --verify
CMD ["/opt/lab/bin/python", "tools/check_green.py"]
