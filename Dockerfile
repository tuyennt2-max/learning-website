FROM node:22-alpine AS styles
WORKDIR /build
RUN npm install --no-save tailwindcss@3.4.17
COPY src/templates templates
COPY src/static/css/input.css .
RUN npx tailwindcss -i input.css --content './templates/**/*.html' -o app.css --minify

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements /requirements
ARG PROFILE=production
RUN pip install --no-cache-dir -r /requirements/${PROFILE}.txt && useradd --create-home web
COPY --chown=web:web src/ .
COPY --from=styles /build/app.css static/css/app.css
USER web
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
