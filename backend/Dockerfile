FROM python:3.11-slim

# Install poetry
RUN pip install poetry

# Set the working directory to where the app will live
WORKDIR /code

# Copy poetry files from the local 'backend' folder into the container
COPY pyproject.toml poetry.lock* ./

# Configure poetry to NOT create a virtual environment inside the container
RUN poetry config virtualenvs.create false

# Install all dependencies (now includes passlib from your pyproject.toml)
RUN poetry install --no-interaction --no-ansi --no-root

# Copy everything from your local 'backend' folder (including src) into /code
COPY . .

# IMPORTANT: Set PYTHONPATH to /code so it can find the 'src' package
ENV PYTHONPATH=/code

# Make port available
EXPOSE 8000

# Run the application pointing to the correct path
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]