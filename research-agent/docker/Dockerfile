FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir \
    langgraph==0.0.20 \
    langchain==0.1.5 \
    langchain-anthropic==0.1.1 \
    langchain-openai==0.0.5 \
    langchain-community==0.0.17 \
    tavily-python==0.3.1 \
    fastapi==0.109.0 \
    uvicorn[standard]==0.27.0 \
    python-dotenv==1.0.0 \
    pydantic==2.5.3
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
