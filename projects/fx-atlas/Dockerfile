FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 FX_DB=/app/runtime/agent.sqlite
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 atlas
COPY fx/ fx/
COPY web/ web/
COPY server.py run.py research_csv.py research_ultimate.py stream.py ./
RUN mkdir runtime && chown -R atlas:atlas /app/runtime
USER atlas
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=3)"
CMD ["python","-m","uvicorn","server:app","--host","0.0.0.0","--port","8000"]
