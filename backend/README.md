# AeroPath Voyage Finder Backend

This is the Flask backend for the AeroPath Voyage Finder application, which provides real-time flight search functionality using the Amadeus API.

## Prerequisites

- Python 3.8+
- pip (Python package manager)

## Setup

1. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   - Copy `.env.example` to `.env`
   - Update the Amadeus API credentials in `.env` if needed

## Running the Backend

1. **Development server**:
   ```bash
   python app.py
   ```
   The server will start at `http://localhost:5000`

2. **Production server** (using Gunicorn):
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

## API Endpoints

### Health Check
- `GET /api/health`
  - Returns the status of the API

### Flight Search
- `GET /api/flights/search`
  - Parameters:
    - `origin`: Origin airport code (e.g., "LHR")
    - `destination`: Destination airport code (e.g., "JFK")
    - `departureDate`: Departure date in YYYY-MM-DD format
    - `travelClass`: (Optional) Travel class (default: ECONOMY)
    - `directOnly`: (Optional) Show only direct flights (default: false)

## Environment Variables

- `AMADEUS_API_KEY`: Your Amadeus API key
- `AMADEUS_API_SECRET`: Your Amadeus API secret
- `AMADEUS_BASE_URL`: Amadeus API base URL (default: https://test.api.amadeus.com)

## Development

### Testing
To test the API endpoints, you can use tools like curl or Postman.

Example:
```bash
curl "http://localhost:5000/api/flights/search?origin=LHR&destination=JFK&departureDate=2023-12-25"
```

### Linting
```bash
flake8 app.py
```

## Deployment

For production deployment, consider using:
- Gunicorn with Nginx as a reverse proxy
- Environment variables for sensitive configuration
- Process manager like PM2 or Supervisor

## License

This project is licensed under the MIT License.
