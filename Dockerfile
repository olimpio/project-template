FROM python:3.12.16-bookworm@sha256:1881c05f01b230414fa4b1fc23f0ac4890a34d1ebdfddbf8e06324dc0bf02ff3

ARG TARGETARCH
RUN set -eu; \
    case "$TARGETARCH" in \
        amd64) arch=x64; sum=551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb ;; \
        arm64) arch=arm64; sum=e4a487ee7ccd7d3a7f7ec08657610aa3606637dab924210b3aee62570fb4b080 ;; \
        *) echo "Arquitetura indisponível para o Gitleaks: $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL --retry 3 --max-time 120 \
      "https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_${arch}.tar.gz" \
      -o /tmp/gitleaks.tar.gz; \
    echo "$sum  /tmp/gitleaks.tar.gz" | sha256sum --check; \
    tar -xOzf /tmp/gitleaks.tar.gz gitleaks > /usr/local/bin/gitleaks; \
    chmod 755 /usr/local/bin/gitleaks; \
    rm /tmp/gitleaks.tar.gz; \
    gitleaks version

ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1
WORKDIR /workspace
RUN git init --quiet --initial-branch=main && chown -R 65532:65532 /workspace
COPY --chown=65532:65532 . .
USER 65532:65532
CMD ["python3", "scripts/project.py", "test"]
