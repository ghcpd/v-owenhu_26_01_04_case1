FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN python -m pip install --upgrade pip && pip install -r requirements.txt
CMD ["/bin/bash", "-lc", "TARGET_MODULE=./input.py python -m pytest -q"]
