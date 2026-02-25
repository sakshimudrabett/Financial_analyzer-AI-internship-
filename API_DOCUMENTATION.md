# API Documentation

## Overview

This document provides detailed API reference for the Financial Document Analyzer.

**Base URL**: `http://localhost:8000`  
**Authentication**: None required (add API key auth as needed)  
**Content-Type**: `application/json` (with multipart for file uploads)

---

## Endpoints

### 1. Health Check

#### `GET /`
Basic health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "Financial Document Analyzer",
  "version": "2.0.0",
  "worker_status": "redis_available" | "offline"
}
```

#### `GET /health`
Detailed health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000000",
  "redis_worker": true,
  "database": "connected"
}
```

---

### 2. Document Analysis

#### `POST /analyze`
Upload a PDF document and initiate analysis.

**Parameters:**
- `file` (file, required): PDF document
- `query` (string, optional): Specific analysis question
- `use_queue` (boolean, optional, default=true): Use queue worker if available

**cURL Example:**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@tesla_10k.pdf" \
  -F "query=Analyze revenue growth and profitability trends" \
  -F "use_queue=true"
```

**Response (Queued):**
```json
{
  "status": "enqueued",
  "document_id": "doc_550e8400_e29b",
  "analysis_id": "analysis_6ba7_b810",
  "file_processed": "tesla_10k.pdf",
  "query": "Analyze revenue growth and profitability trends",
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "queue_position": 1,
  "priority": 5,
  "check_status_at": "/status/analysis_6ba7_b810"
}
```

**Response (Synchronous - Redis unavailable):**
```json
{
  "status": "completed",
  "document_id": "doc_550e8400_e29b",
  "analysis_id": "analysis_6ba7_b810",
  "file_processed": "tesla_10k.pdf",
  "query": "Analyze revenue growth and profitability trends",
  "analysis": "Document verified as 10-K filing for Tesla, Inc..."
}
```

**Errors:**
- `400 Bad Request`: No file uploaded or file is not PDF
- `500 Internal Server Error`: Processing error

---

#### `GET /status/{analysis_id}`
Get status and results of an analysis job.

**Parameters:**
- `analysis_id` (path, required): ID from `/analyze` response

**cURL Example:**
```bash
curl "http://localhost:8000/status/analysis_6ba7_b810"
```

**Response (Processing):**
```json
{
  "analysis_id": "analysis_6ba7_b810",
  "status": "processing",
  "query": "Analyze revenue growth and profitability trends",
  "created_at": "2024-01-15T10:30:00.000000",
  "updated_at": "2024-01-15T10:35:00.000000"
}
```

**Response (Completed):**
```json
{
  "analysis_id": "analysis_6ba7_b810",
  "status": "completed",
  "query": "Analyze revenue growth and profitability trends",
  "created_at": "2024-01-15T10:30:00.000000",
  "updated_at": "2024-01-15T11:00:00.000000",
  "verification_result": "✅ Verified as 10-K Filing\nCompany: Tesla, Inc.\nFiscal Year: 2023\nStandards: SEC GAAP compliance confirmed",
  "financial_analysis": "Revenue Analysis:\n- 2023 Revenue: $81.5B\n- YoY Growth: 18.8%...",
  "investment_recommendations": "Investment Grade: A-\nValuation: $175 fair value...",
  "risk_assessment": "Overall Risk: Medium\nKey Risks:\n1. Regulatory Risk (Medium)...",
  "processing_duration": 45.23,
  "confidence_score": 0.85
}
```

**Response (Failed):**
```json
{
  "analysis_id": "analysis_6ba7_b810",
  "status": "failed",
  "error": "Error message describing what went wrong"
}
```

**Errors:**
- `404 Not Found`: Analysis ID doesn't exist
- `500 Internal Server Error`: Database error

---

### 3. Documents

#### `GET /documents`
List uploaded financial documents.

**Parameters:**
- `skip` (integer, optional, default=0): Skip first N documents
- `limit` (integer, optional, default=10): Return N documents

**cURL Example:**
```bash
curl "http://localhost:8000/documents?skip=0&limit=10"
```

**Response:**
```json
{
  "count": 3,
  "documents": [
    {
      "id": "doc_550e8400_e29b",
      "filename": "tesla_10k.pdf",
      "company": "Tesla, Inc.",
      "document_type": "10-K",
      "fiscal_period": "FY 2023",
      "upload_time": "2024-01-15T10:30:00.000000"
    },
    {
      "id": "doc_6ba7_b810_9473",
      "filename": "apple_q1_earnings.pdf",
      "company": "Apple Inc.",
      "document_type": "10-Q",
      "fiscal_period": "Q1 2024",
      "upload_time": "2024-01-14T15:45:00.000000"
    }
  ]
}
```

**Errors:**
- `500 Internal Server Error`: Database error

---

### 4. Queue Management

#### `GET /queue/stats`
Get Redis queue worker statistics (if available).

**cURL Example:**
```bash
curl "http://localhost:8000/queue/stats"
```

**Response (Redis Available):**
```json
{
  "status": "active",
  "stats": {
    "pending": 3,
    "started": 1,
    "finished": 15,
    "failed": 0
  }
}
```

**Response (Redis Unavailable):**
```json
{
  "status": "redis_unavailable",
  "message": "Redis queue worker not available. Analyses run synchronously."
}
```

---

## Data Models

### FinancialDocument
```json
{
  "id": "string",
  "filename": "string",
  "original_filename": "string",
  "file_path": "string",
  "file_size": 12345,
  "upload_timestamp": "2024-01-15T10:30:00",
  "content_type": "application/pdf",
  "company_name": "string",
  "document_type": "10-K|10-Q|Annual Report",
  "fiscal_period": "Q1 2024|FY 2023",
  "is_valid": "yes|no|unknown",
  "validation_notes": "string"
}
```

### AnalysisResult
```json
{
  "id": "string",
  "document_id": "string",
  "user_query": "string",
  "status": "pending|processing|completed|failed",
  "verification_result": "string",
  "financial_analysis": "string",
  "investment_recommendations": "string",
  "risk_assessment": "string",
  "processing_duration": 45.23,
  "confidence_score": 0.85,
  "error_message": "string (if failed)"
}
```

---

## Error Handling

All errors return HTTP status codes and error messages:

```json
{
  "detail": "Error description"
}
```

### Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request (invalid input) |
| 404 | Not Found (resource doesn't exist) |
| 500 | Internal Server Error |

---

## Rate Limiting

- No rate limiting by default
- Recommended: Add authentication and rate limiting for production

---

## Authentication

Currently no authentication. For production, add:

1. **API Key Authentication**
   ```bash
   curl -H "X-API-Key: your_key" http://localhost:8000/...
   ```

2. **JWT Token Authentication**
   ```bash
   curl -H "Authorization: Bearer your_token" http://localhost:8000/...
   ```

---

## Timeouts

- File upload timeout: 30 seconds
- Analysis timeout: 5 minutes (configurable)
- Queue worker timeout: 10 minutes per job

---

## Batch Operations

For multiple documents, use a loop:

```bash
for file in *.pdf; do
  curl -X POST "http://localhost:8000/analyze" \
    -F "file=@$file"
done
```

---

## Webhooks (Future)

Add webhook support for real-time notifications when analysis completes:

```python
# Future implementation
POST /webhook/register
{
  "url": "https://your-app.com/callback",
  "events": ["analysis.completed", "analysis.failed"]
}
```

---

## SDK Examples

### Python
```python
import requests

# Upload and analyze
response = requests.post(
    "http://localhost:8000/analyze",
    files={"file": open("report.pdf", "rb")},
    data={"query": "Analyze profitability"}
)
print(response.json())

# Check status
analysis_id = response.json()["analysis_id"]
status = requests.get(f"http://localhost:8000/status/{analysis_id}")
print(status.json())
```

### JavaScript
```javascript
const formData = new FormData();
formData.append("file", document.getElementById("file").files[0]);
formData.append("query", "Analyze profitability");

const response = await fetch("http://localhost:8000/analyze", {
  method: "POST",
  body: formData
});

const result = await response.json();
console.log(result);
```

### cURL
```bash
# Upload
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@report.pdf" \
  -F "query=Analyze profitability"

# Check status
curl "http://localhost:8000/status/analysis_id"
```

---

## Version History

### v2.0.0 (Current)
- ✅ All 19 bugs fixed
- ✅ Database integration
- ✅ Queue worker support
- ✅ Comprehensive API documentation

### v1.0.0 (Original)
- ❌ Multiple bugs
- ❌ No database
- ❌ No concurrent handling

---

## Support

For API issues:
1. Check status at `/health`
2. Review logs in server output
3. Check `/docs` for interactive documentation
4. See troubleshooting in README.md
