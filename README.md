# AeroPath Voyage Finder

A modern web application for searching and booking flights with real-time flight data from the Amadeus API.

## Features

- 🔍 Search for flights with real-time data
- ✈️ View flight details including price, duration, and stops
- 💾 Save your bookings
- 🔄 Real-time flight status and availability
- 🎨 Modern, responsive UI built with React and Shadcn UI

## Prerequisites

- Node.js 16+ and npm 8+
- Python 3.8+
- pip (Python package manager)

## Getting Started

### 1. Clone the repository

```bash
git clone <repository-url>
cd aero-path-voyage-finder
```

### 2. Set up the Backend

```bash
# Navigate to the backend directory
cd backend

# Create and activate a virtual environment (recommended)
python -m venv venv
# On Windows:
.\venv\Scripts\Activate
# On macOS/Linux:
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Set up the Frontend

```bash
# Navigate to the project root
aero-path-voyage-finder

# Install Node.js dependencies
npm install
```

## Running the Application

### Option 1: Run with PowerShell (Windows)

1. Right-click on `run-dev.ps1` and select "Run with PowerShell"
2. This will start both the backend and frontend servers

### Option 2: Manual Setup

#### Start the Backend

```bash
cd backend
python app.py
```

The backend server will start at `http://localhost:5000`

#### Start the Frontend

In a new terminal:

```bash
# From the project root
npm run dev
```

The frontend will be available at `http://localhost:8080`

## Environment Variables

### Backend

Create a `.env` file in the `backend` directory with the following content:

```
AMADEUS_API_KEY=your_amadeus_api_key
AMADEUS_API_SECRET=your_amadeus_api_secret
AMADEUS_BASE_URL=https://test.api.amadeus.com
```

## Project Structure

- `/backend` - Flask server and API endpoints
  - `app.py` - Main Flask application
  - `requirements.txt` - Python dependencies
- `/src` - Frontend React application
  - `/components` - Reusable UI components
  - `/pages` - Application pages
  - `/hooks` - Custom React hooks

## API Endpoints

- `GET /api/health` - Health check
- `GET /api/flights/search` - Search for flights
  - Query Parameters:
    - `origin`: Origin airport code (e.g., "LHR")
    - `destination`: Destination airport code (e.g., "JFK")
    - `departureDate`: Departure date (YYYY-MM-DD)
    - `travelClass`: (Optional) Travel class (default: ECONOMY)
    - `directOnly`: (Optional) Show only direct flights (default: false)

## Development

### Backend

```bash
# Run with hot-reload
flask --app app.py --debug run

# Run with Gunicorn (production)
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Frontend

```bash
# Development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Troubleshooting

- **Backend not starting**: Ensure port 5000 is available
- **Frontend not connecting to backend**: Check that the backend is running and the proxy is configured correctly in `vite.config.ts`
- **API errors**: Verify your Amadeus API credentials in the `.env` file

## License

This project is licensed under the MIT License.
- Edit files directly within the Codespace and commit and push your changes once you're done.

## What technologies are used for this project?

This project is built with:

- Vite
- TypeScript
- React
- shadcn-ui
- Tailwind CSS

## How can I deploy this project?

Simply open [Lovable](https://lovable.dev/projects/a4f93843-867d-41ed-adb5-3c413d0cf2f0) and click on Share -> Publish.

## Can I connect a custom domain to my Lovable project?

Yes, you can!

To connect a domain, navigate to Project > Settings > Domains and click Connect Domain.

Read more here: [Setting up a custom domain](https://docs.lovable.dev/tips-tricks/custom-domain#step-by-step-guide)
# AeroPath_Optimizer
