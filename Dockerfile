# Base Image
FROM python:3.12-slim

# Environment variables (optional)
# ENV ...

# Create application directory
WORKDIR /shopping-agent

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Streamlit port
EXPOSE 8501

# Start application
CMD ["sh", "-c", "python setup_db.py && streamlit run app.py --server.address=0.0.0.0"]