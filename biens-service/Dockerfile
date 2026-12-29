FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBUG=False
ENV SEED_DATA=true

WORKDIR /app

# Dependencies first: this layer is cached until requirements.txt changes.
COPY requirements.txt /app/
# pip is only needed for the build: removing it also removes its vulnerabilities (Trivy).
RUN pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip

COPY . .

RUN python manage.py collectstatic --noinput \
    && chmod +x entrypoint.sh

# Non-root user with a numeric UID (Kubernetes runAsNonRoot can verify it).
# It owns /app so SQLite can write its database file there.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser /app
USER 10001

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
CMD ["gunicorn", "biens_project.wsgi:application", "--bind", "0.0.0.0:8000", "--no-control-socket"]