FROM python:3.12-slim

WORKDIR /app
COPY server.py ./
COPY redteam/ ./redteam/
COPY views/ ./views/

ENV PYTHONUNBUFFERED=1
ENV RED_TEAM_HOST=0.0.0.0
ENV PORT=8000
ENV RED_TEAM_RESULTS_CSV=/data/results.csv

VOLUME ["/data"]
EXPOSE 8000
CMD ["python", "server.py"]