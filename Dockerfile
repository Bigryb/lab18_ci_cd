FROM python:3.12-slim AS builder

WORKDIR /build

COPY dist/requirements.txt .
COPY dist/*.whl .

RUN python -m pip install \
    --no-cache-dir \
    --prefix=/install \
    -r requirements.txt \
    && python -m pip install \
    --no-cache-dir \
    --no-deps \
    --prefix=/install \
    ./*.whl


FROM python:3.12-slim

ARG APP_VERSION=development

ENV APP_VERSION=${APP_VERSION}
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=builder /install /usr/local

RUN useradd --create-home robot

USER robot

EXPOSE 8000

CMD ["waitress-serve", "--listen=0.0.0.0:8000", "app.main:app"]