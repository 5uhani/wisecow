FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PATH="/usr/games:${PATH}"

RUN apt-get update \
    && apt-get install -y --no-install-recommends fortune-mod cowsay netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Run as non-root
RUN useradd -r -u 10001 -m wisecow
RUN mkdir -p /app && chown wisecow:wisecow /app
WORKDIR /app
COPY --chown=wisecow:wisecow wisecow.sh /app/wisecow.sh
RUN chmod +x /app/wisecow.sh

USER wisecow
EXPOSE 4499
CMD ["/app/wisecow.sh"]
