@echo off
echo Starting Meta SAM Hover Segment Backend...
start cmd /k "cd backend && venv\Scripts\activate && python server.py"

echo Starting Meta SAM Hover Segment Frontend...
start cmd /k "cd frontend && npm run dev"

echo.
echo ==================================================
echo SAM Backend will be running at http://localhost:8000
echo SAM Frontend will be running at http://localhost:5173
echo.
echo Note: On the first run, the backend will download a ~375MB model.
echo This might take a few minutes before the backend becomes ready.
echo ==================================================
