FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 65432

# Прапорець -u потрібен, щоб логи (print / logging) одразу з'являлися в терміналі
CMD ["python", "-u", "server.py"]