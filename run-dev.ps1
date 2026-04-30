# Windows PowerShell script to run both frontend and backend servers

# Function to check if a command exists
function Command-Exists {
    param ($command)
    $exists = $null -ne (Get-Command $command -ErrorAction SilentlyContinue)
    return $exists
}

# Check if Python is installed
if (-not (Command-Exists "python")) {
    Write-Host "Python is not installed or not in PATH. Please install Python 3.8+ and try again." -ForegroundColor Red
    exit 1
}

# Check if pip is installed
if (-not (Command-Exists "pip")) {
    Write-Host "pip is not installed. Please install pip and try again." -ForegroundColor Red
    exit 1
}

# Check if Node.js is installed
if (-not (Command-Exists "node")) {
    Write-Host "Node.js is not installed. Please install Node.js and try again." -ForegroundColor Red
    exit 1
}

# Check if npm is installed
if (-not (Command-Exists "npm")) {
    Write-Host "npm is not installed. Please install npm and try again." -ForegroundColor Red
    exit 1
}

Write-Host "Starting development environment..." -ForegroundColor Green

# Start the backend server in a new PowerShell window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; python -m venv venv; .\venv\Scripts\Activate; pip install -r requirements.txt; python app.py"

# Start the frontend in the current window
Write-Host "Starting frontend server..." -ForegroundColor Cyan
cd frontend
npm install
npm run dev

# Keep the window open
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
