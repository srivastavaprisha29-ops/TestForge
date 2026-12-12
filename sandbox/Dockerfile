FROM python:3.11-slim
RUN pip install --no-cache-dir pytest==8.3.5
USER 65534:65534
WORKDIR /work
ENTRYPOINT ["python","-m","pytest","-q","-p","no:cacheprovider","/work/test_oracle.py"]
