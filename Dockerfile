FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY input.py input_backup.py test_*.py ./
COPY run_test.sh .

RUN chmod +x run_test.sh

CMD ["./run_test.sh"]
