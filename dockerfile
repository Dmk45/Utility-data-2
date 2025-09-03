# 1. Start from Playwright’s Python image (has browsers + dependencies)
FROM mcr.microsoft.com/playwright/python:latest

# 2. Set working dir
WORKDIR /app

# 3. Install Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy your code in
COPY . .

# 5. Make the shell script executable
RUN chmod +x execute.sh

# 6. (Optional) Install browser binaries if missing
RUN playwright install

# 7. Default command: run the shell wrapper with your CSV
CMD ["bash", "execute.sh", "./Data collection - Sheet1.csv"]