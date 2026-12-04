FROM python:3.13-slim-bookworm
RUN printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d \
 && apt-get update && apt-get install -y --no-install-recommends ffmpeg squeezelite \
 && rm -rf /var/lib/apt/lists/* && pip install --no-cache-dir aiohttp==3.13.2 \
 && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin cp-audio
COPY audio_agent18.py run.py /opt/cp-audio/
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "/opt/cp-audio/run.py"]
