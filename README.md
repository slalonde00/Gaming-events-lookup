# Gaming Events Lookup

A local AI-powered FastAPI chatbot for discovering gaming social events in Laval and Montreal and reserving meetup spots.

## Features

- Chat with a local language model through an OpenAI-compatible API
- Search seeded gaming events by city
- View event IDs, categories, venues, addresses, schedules, costs, and availability
- Book meetup spots and track party size
- Store events and bookings in SQLite
- Inspect bookings through a JSON API endpoint

## Technology

- Python 3
- FastAPI
- Pydantic
- SQLite
- OpenAI Python client
- LM Studio or Ollama with an OpenAI-compatible endpoint

## Requirements

- Python 3.10 or newer
- A local OpenAI-compatible model server
- `pip`

## Installation

```bash
git clone https://github.com/slalonde00/Gaming-events-lookup.git
cd Gaming-events-lookup
python -m venv .venv
```

Activate the virtual environment:

```bash
# macOS/Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install fastapi uvicorn openai pydantic
```

## Local model configuration

The application reads model settings from `Config.py`.

The default configuration uses LM Studio:

```python
LOCAL_AI_BASE_URL = "http://localhost:1234/v1"
LOCAL_AI_API_KEY = "not-needed"
LOCAL_MODEL_NAME = "local-model"
```

To use Ollama, start a model with its OpenAI-compatible endpoint enabled and update `Config.py`:

```python
LOCAL_AI_BASE_URL = "http://localhost:11434/v1"
LOCAL_AI_API_KEY = "not-needed"
LOCAL_MODEL_NAME = "your-ollama-model-name"
```

## Running the application

Start your local model server, then run:

```bash
uvicorn Main:app --reload
```

The API is available at `http://localhost:8000`.

Interactive API documentation is available at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API usage

### Chat

Send a message to the chatbot:

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"demo-user","message":"What gaming events are happening in Montreal?"}'
```

Example response:

```json
{
  "reply": "Here are the gaming events currently available in Montreal..."
}
```

Example request to make a booking:

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"demo-user","message":"Book event evt_lav_01 for Alex with a party size of 2"}'
```

### View bookings

```bash
curl "http://localhost:8000/bookings"
```

## Database

On first startup, the application creates `gaming_events.db` and seeds it with gaming events in Laval and Montreal.

Bookings reduce the available spots for the selected event. The SQLite database is created locally and is not reset unless it is deleted or modified.

## Project structure

```text
Config.py       Local AI and database configuration
Database.py     SQLite event and booking operations
Schemas.py      Pydantic chat request and response models
Tools.py        Chat tools exposed to the local model
llm_service.py  Local model integration and conversation handling
Main.py         FastAPI application and API routes
LICENSE         GNU General Public License v3.0
```

## License

This project is licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE).
