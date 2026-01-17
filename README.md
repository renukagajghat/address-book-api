# Address Book API

A REST API built with FastAPI for managing addresses with geographic coordinates. You can create, update, delete addresses and search for addresses within a specific distance from given coordinates.

## What's Included

- Full CRUD operations for addresses
- Coordinate validation (lat/long ranges)
- SQLite database for data persistence
- Distance-based search using Haversine formula
- Interactive API docs via Swagger UI

## Setup

Make sure you have Python 3.8+ installed.

1. Clone or download this repository

2. Navigate to the project folder:
   ```bash
   cd "address book application"
   ```

3. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   ```

4. Activate it:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

5. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the App

Start the server:
```bash
uvicorn main:app --reload
```

The `--reload` flag auto-restarts the server when you make code changes.

Once running, you can access:
- API root: http://localhost:8000
- Swagger docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

All endpoints are under `/api/v1/addresses`:

- `POST /api/v1/addresses` - Create new address
- `GET /api/v1/addresses` - List all addresses (supports `skip` and `limit` query params)
- `GET /api/v1/addresses/{id}` - Get address by ID
- `PUT /api/v1/addresses/{id}` - Update address
- `DELETE /api/v1/addresses/{id}` - Delete address
- `POST /api/v1/addresses/search/distance` - Search by distance (JSON body)
- `GET /api/v1/addresses/search/distance` - Search by distance (query params)

## Example Usage

### Create Address

Example - Mumbai, Maharashtra, India:
```bash
curl -X POST "http://localhost:8000/api/v1/addresses" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Gateway of India",
    "street": "Apollo Bunder",
    "city": "Mumbai",
    "state": "Maharashtra",
    "country": "India",
    "postal_code": "400001",
    "latitude": 18.9220,
    "longitude": 72.8347
  }'
```

### Get All Addresses
```bash
curl "http://localhost:8000/api/v1/addresses"
```

### Search by Distance

Example - Search from Mumbai, Maharashtra, India:
```bash
curl -X POST "http://localhost:8000/api/v1/addresses/search/distance" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 19.0760,
    "longitude": 72.8777,
    "distance_km": 10.0
  }'
```

Or using GET:
```bash
curl "http://localhost:8000/api/v1/addresses/search/distance?latitude=19.0760&longitude=72.8777&distance_km=10.0"
```

## Project Structure

```
address book application/
├── main.py              # FastAPI app entry point
├── requirements.txt     # Dependencies
└── app/
    ├── database.py      # DB connection setup
    ├── models.py        # SQLAlchemy models
    ├── schemas.py       # Pydantic validation schemas
    ├── utils.py         # Distance calculation helper
    └── routers/
        └── addresses.py # API route handlers
```

## Database

The app uses SQLite. The database file `address_book.db` gets created automatically when you first run the app.

Address table includes: id, name, street, city, state, country, postal_code, latitude, longitude, created_at, updated_at.

## Distance Search

The distance search uses the Haversine formula to calculate great-circle distances between coordinates. Results are sorted by distance (nearest first).

## Testing

Easiest way to test is using the Swagger UI at http://localhost:8000/docs. You can try all endpoints directly from your browser.

## Notes

- The database file and log file are created in the project root
- Logs are written to both console and `address_book.log` file
- All coordinate values are validated (lat: -90 to 90, long: -180 to 180)
- If port 8000 is busy, use `--port` flag: `uvicorn main:app --reload --port 8001`
