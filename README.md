# Alert Research Assistant

A FastAPI-based fraud detection proof-of-concept application that evaluates transaction risk and makes approval/decline decisions.

## Features

- **Health Check Endpoint**: `/health` - Returns server status
- **Decision Endpoint**: `/decide` - Evaluates transaction risk and returns decision
- **Simple Heuristic Model**: Basic risk scoring based on transaction amount
- **Configurable Thresholds**: Alert and decline thresholds for risk management

## API Endpoints

### Health Check
```bash
GET /health
```
Returns: `{"ok": true}`

### Transaction Decision
```bash
POST /decide
Content-Type: application/json

{
  "txn_id": "T001",
  "amount": 890.00,
  "currency": "GBP",
  "account_id": "A456",
  "customer_id": "U001",
  "merchant_id": "M123",
  "merchant_category": "5967",
  "channel": "ECOM",
  "device_id": "dvc-001",
  "device_is_new": true
}
```

Returns:
```json
{
  "txn_id": "T001",
  "score": 0.99,
  "decision": "DECLINE",
  "reasons": ["MODEL:score=0.99>=0.95"],
  "policy_version": "step1-toy-0.1",
  "model_version": "toy-heuristic-0.1"
}
```

## Risk Scoring Logic

The current implementation uses a simple heuristic:
- Base score: 0.30 + (amount / 1000.0)
- Higher amounts result in higher risk scores
- Scores are capped between 0.0 and 0.99

## Decision Thresholds

- **DECLINE**: Score >= 0.95
- **ALERT**: Score >= 0.85
- **APPROVE**: Score < 0.85

## Setup and Installation

1. Clone the repository:
```bash
git clone https://github.com/kbalamurugantup/alert-research-agent.git
cd alert-research-assistant
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the server:
```bash
PYTHONPATH=/path/to/alert-research-assistant python -m uvicorn services.api.app:app --reload --host 127.0.0.1 --port 8001
```

## Testing

Test the health endpoint:
```bash
curl -X GET "http://127.0.0.1:8001/health"
```

Test the decision endpoint:
```bash
curl -X POST "http://127.0.0.1:8001/decide" \
  -H "Content-Type: application/json" \
  -d '{"txn_id": "T001", "amount": 890.00, "currency": "GBP", "account_id": "A456", "customer_id": "U001", "merchant_id": "M123", "merchant_category": "5967", "channel": "ECOM", "device_id": "dvc-001", "device_is_new": true}'
```

## Project Structure

```
alert-research-assistant/
├── data/
│   └── input/
│       └── T001.json          # Sample transaction data
├── services/
│   └── api/
│       ├── __init__.py
│       └── app.py             # FastAPI application
├── requirements.txt           # Python dependencies
├── main.py                   # Module import file
└── README.md                 # This file
```

## Dependencies

- FastAPI: Web framework for building APIs
- Uvicorn: ASGI server for running FastAPI applications
- Pydantic: Data validation and settings management

## Version Information

- Policy Version: step1-toy-0.1
- Model Version: toy-heuristic-0.1
