ARG BUILD_ARCH=aarch64
ARG BUILD_FROM=ghcr.io/home-assistant/${BUILD_ARCH}-base:latest
FROM ${BUILD_FROM}

COPY requirements.txt /app/requirements.txt
RUN apk add --no-cache python3 py3-pip \
    && apk add --no-cache --virtual .build-deps build-base python3-dev \
    && pip3 install --no-cache-dir --break-system-packages -r /app/requirements.txt \
    && apk del .build-deps

COPY bot.py /app/bot.py
COPY run.sh /run.sh
RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
