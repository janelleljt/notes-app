# start from base python image (could be ubuntu or others)
FROM python:3.11

# set working directory and copy requirements file
WORKDIR /app

# Copy requirements into working directory
COPY requirements.txt .

# Runs pip install in the container to install dependencies
RUN pip install  -r requirements.txt

# Copies all files from the current directory to the working directory in the container
COPY . .

# Command to run the application when the container starts
CMD ["streamlit", "run", "main.py"]