# Weather API

A lightweight FastAPI service that fetches current weather conditions from Visual Crossing and caches responses in Redis.

## Project Structure

- `main.py` — FastAPI application and Redis caching logic.
- `Dockerfile` — Builds a single container image with Python 3.12, `redis-server`, and application dependencies.
- `entrypoint.sh` — Starts Redis, waits until it responds to `redis-cli ping`, and runs Uvicorn with graceful shutdown handling.
- `requirements.txt` — Python dependencies (`fastapi`, `uvicorn[standard]`, `redis`, `requests`).
- `.dockerignore` — Files and directories excluded from the Docker build context.

## How It Works

1. Clients send a `POST /` request with `city_name` and `country_code` in the JSON body.
2. The service checks Redis (`localhost:6379`, DB `0`) using the normalized key `<city_name> <country_code>` (trimmed and lowercased).
3. On a cache miss, it queries Visual Crossing's timeline endpoint (`unitGroup=metric`, `include=current`, `elements=datetime,temp,humidity`) and caches the `currentConditions` JSON string for `1500` seconds (25 minutes).
4. It returns `{"data": "..."}` on success or `{"error": "No weather data found for <city_name> <country_code>."}` if no data is available.

## Running with Docker

Build the image:

```bash
docker build -t weather-api .
```

Run the container (includes an internal Redis server on `127.0.0.1:6379` and serves the API on port `8000`):

```bash
docker run --rm -p 8000:8000 weather-api
```

### Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | Bind host for Uvicorn |
| `PORT` | `8000` | Listen port for Uvicorn |

## Running Locally (Without Docker)

Ensure a Redis server is running on `localhost:6379`, then install dependencies and start Uvicorn:

```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

## API Usage

### `POST /`

Request body:

```json
{
  "city_name": "London",
  "country_code": "UK"
}
```

Example with `curl`:

```bash
curl -X POST http://localhost:8000/ \
  -H "Content-Type: application/json" \
  -d '{"city_name": "London", "country_code": "UK"}'
```

Example with PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/ -ContentType "application/json" -Body '{"city_name":"London","country_code":"UK"}'
```

Interactive OpenAPI docs are available at `http://localhost:8000/docs` while the server is running.
