# ---- Stage 1: build de dependências ----
FROM python:3.12-slim AS builder

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ---- Stage 2: imagem final ----
FROM python:3.12-slim

WORKDIR /app

# Cria usuário não-root com home explícito.
# Sem "--home", o adduser --system usa /nonexistent como home e o Python
# procuraria o site-packages do usuário no lugar errado.
RUN addgroup --system app \
    && adduser --system --ingroup app --home /home/app app

COPY --from=builder /root/.local /home/app/.local
COPY . .

# HOME precisa apontar para /home/app para o Python resolver
# /home/app/.local/lib/python3.12/site-packages (instalação --user).
ENV HOME=/home/app
ENV PATH=/home/app/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

RUN chown -R app:app /app /home/app
USER app

EXPOSE 5000

# --preload: importa app.py uma única vez no master (antes do fork),
# garantindo que o init_db() rode uma vez só.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "--preload", "app:app"]
