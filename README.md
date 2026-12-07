
## How to Run the Project Locally

### Prerequisites
- Python 3.14+
- Node.js and npm
- Git

### 1. Start the Backend

Open a terminal and run:

```bash
cd ~/student-course-planner/backend

# Activate the Python virtual environment
source .venv/bin/activate

# Start the FastAPI backend
uvicorn app.main:app --reload
```

The backend will run at:

http://localhost:8000

API documentation (Swagger UI):

http://localhost:8000/docs

### 2. Start the Frontend

Open a **second terminal** and run:

```bash
cd ~/student-course-planner/frontend

# Install dependencies (first time only)
npm install

# Start the React development server
npm run dev
```

The frontend will run at:

http://localhost:5173

### 3. Access the Application

Open your browser and visit:

http://localhost:5173

Keep both terminal windows running while using the application.

To stop either server, press `Ctrl + C` in its terminal.
