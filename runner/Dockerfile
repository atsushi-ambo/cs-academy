FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e
WORKDIR /tmp
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && python -m pip uninstall -y pip \
    && rm -rf /usr/local/lib/python3.13/ensurepip \
    && install -d -m 0755 /opt/academy
COPY --chmod=0444 sandbox.py /opt/academy/sandbox.py
USER 65532:65532
ENTRYPOINT ["python", "-I", "-B", "-u", "/opt/academy/sandbox.py"]
