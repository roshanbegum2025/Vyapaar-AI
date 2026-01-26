# Vyappar AI Assistant

A voice-first, multilingual AI trade assistant designed for India's agricultural markets (mandis). The system enables fair, inclusive, transparent, and efficient trade between buyers and vendors across languages, literacy levels, and connectivity constraints.

## Architecture

MandiAI follows a microservices architecture with offline-first capabilities:

- **Voice Processing Service**: Speech-to-text and text-to-speech for Indian languages
- **Translation Service**: Multilingual translation with agricultural terminology
- **Price Discovery Service**: Real-time price analysis and market trends
- **Negotiation Assistant**: AI-powered negotiation guidance
- **Trust & Safety Service**: User reputation and fraud detection
- **Analytics Service**: Market insights and institutional dashboards
- **Financial Inclusion Module**: Credit assessment and payment integration
- **Offline Mode Service**: Connectivity management and data synchronization

## Technology Stack

- **Backend**: Python with FastAPI
- **Databases**: PostgreSQL, Redis, InfluxDB
- **Containerization**: Docker and Docker Compose
- **Testing**: pytest with Hypothesis for property-based testing
- **AI/ML**: scikit-learn, TensorFlow, speech recognition libraries
- **Mobile**: React Native (planned)

## Quick Start

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Start services: `docker-compose up -d`
4. Run tests: `pytest`

## Project Structure

```
mandi-ai/
├── services/                 # Microservices
│   ├── voice-processing/     # Voice processing service
│   ├── translation/          # Translation service
│   ├── price-discovery/      # Price discovery service
│   ├── negotiation/          # Negotiation assistant
│   ├── trust-safety/         # Trust and safety service
│   ├── analytics/            # Analytics service
│   ├── financial-inclusion/  # Financial inclusion module
│   └── offline-mode/         # Offline mode service
├── shared/                   # Shared libraries and utilities
├── infrastructure/           # Docker, database configs
├── tests/                    # Integration and system tests
├── mobile/                   # Mobile application (planned)
└── docs/                     # Documentation
```

## Development

Each service is independently deployable and follows the same structure:
- `app/` - Application code
- `tests/` - Service-specific tests
- `Dockerfile` - Container configuration
- `requirements.txt` - Python dependencies

## Contributing

Please read our contributing guidelines and ensure all tests pass before submitting pull requests.

## License

[License information to be added]
