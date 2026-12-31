FROM python:3.12-slim

WORKDIR /app

COPY sara_block.py requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

CMD ["uvicorn", "sara_block:app", "--host", "0.0.0.0", "--port", "8000"]
