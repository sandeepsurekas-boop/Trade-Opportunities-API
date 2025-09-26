# Trade Opportunities API

A FastAPI service that analyzes market data and provides trade opportunity insights for specific sectors in India.

## Features

- **Sector Analysis**: Get detailed market analysis for specific sectors in India
- **AI-Powered Insights**: Uses Google Gemini API for intelligent market analysis
- **Security**: JWT authentication and rate limiting
- **Caching**: In-memory caching to reduce API calls and improve performance

## API Endpoints

### Authentication

- `POST /token`: Get access token using username and password
- `GET /users/me`: Get current user information

### Sector Analysis

- `GET /analyze/{sector}`: Get market analysis for a specific sector
- `GET /sectors`: Get a list of available sectors for analysis

## Setup Instructions

### Prerequisites

- Python 3.13.3
- [Google Gemini API key](https://ai.google.dev/) (optional, mock data will be used if not provided)

### Installation

1. Clone the repository

```bash
git clone <repository-url>
cd <repository-directory>
```

2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies

```bash
pip install -r requirements.txt
```

### Dependencies

- FastAPI 0.68.0
- Pydantic 1.8.2
- Uvicorn 0.15.0
- Other dependencies listed in requirements.txt

### Docker Setup (Recommended)

Due to compatibility issues with Python 3.13.3, it's recommended to use Docker:

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or using Docker directly
docker build -t trade-opportunities-api .
docker run -p 8000:8000 trade-opportunities-api
```

4. Create a `.env` file based on `.env.example`

```bash
cp .env.example .env
```

5. Edit the `.env` file and add your API keys and configuration

### Running the API

```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the API is running, you can access the interactive API documentation at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Usage Examples

### Authentication

```bash
curl -X POST "http://localhost:8000/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=password123"
```

### Get Sector Analysis

```bash
curl -X GET "http://localhost:8000/analyze/pharmaceuticals" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Available Sectors

The API currently supports the following sectors:

- Pharmaceuticals
- Technology
- Agriculture
- Finance
- Energy

## Security Features

- JWT Authentication
- Rate limiting (60 requests per minute per user)
- Input validation
- CORS protection

## Architecture

The application follows a clean architecture with separation of concerns:

- **Routers**: Handle HTTP requests and responses
- **Services**: Contain business logic for data collection and analysis
- **Auth**: Handle authentication and authorization
- **Middleware**: Implement rate limiting and other cross-cutting concerns
- **Utils**: Provide utility functions and configuration

## License

MIT# Trade-Opportunities-API
# Trade-Opportunities-API
