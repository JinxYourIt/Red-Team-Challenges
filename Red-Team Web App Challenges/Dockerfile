FROM python:3.12-slim

WORKDIR /app
RUN groupadd --system training && useradd --system --gid training --no-create-home training && mkdir -p /data && chown training:training /data
COPY server.py ./
COPY redteam/ ./redteam/
COPY views/ ./views/

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV RED_TEAM_HOST=0.0.0.0
ENV PORT=8000
ENV RED_TEAM_DATABASE_PATH=/data/challenge.db

VOLUME ["/data"]
EXPOSE 8000
USER training
CMD ["python", "server.py"]
