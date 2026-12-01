ARG BUILD_FROM=ghcr.io/home-assistant/amd64-hassio-supervisor:2026.11.0
FROM ${BUILD_FROM}
ENTRYPOINT []
STOPSIGNAL SIGTERM
COPY bootstrap.py ui.html /opt/cp-backup-agent/
COPY public_client /opt/cp-backup-agent/public_client
HEALTHCHECK --interval=20s --timeout=5s --start-period=30s --retries=3 CMD ["python3", "-c", "import json,urllib.request; p=json.load(open('/data/cp-recovery/ready.json'))['ingress_port']; urllib.request.urlopen('http://127.0.0.1:'+str(p)+'/healthz',timeout=3).read()"]
CMD ["python3", "-u", "/opt/cp-backup-agent/bootstrap.py"]
