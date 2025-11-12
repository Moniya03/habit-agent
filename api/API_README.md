# Habit Agent API

AI-powered habit tracking and reinforcement learning system with clean, RESTful API design.

## 🚀 Features

- **User Management**: Create and manage user profiles
- **Habit Tracking**: CRUD operations for habits with goals and preferences
- **Progress Logging**: Daily progress tracking with streaks and sentiment analysis
- **Analytics**: RL-based statistics and performance metrics
- **Standard API Responses**: Consistent response format across all endpoints
- **Error Handling**: Comprehensive error handling with detailed error messages
- **Dependency Injection**: Clean architecture with proper service layer separation

## 📋 API Endpoints

All endpoints are prefixed with `/api/v1`

### User Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/user/create` | Register new user |
| `GET` | `/user/{user_id}` | Get user profile & summary |

### Habit Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/habit/create` | Create a new habit |
| `GET` | `/habit/list/{user_id}` | Get all habits for a user |
| `GET` | `/habit/{habit_id}` | Get habit details |
| `PUT` | `/habit/{habit_id}` | Update a habit |
| `DELETE` | `/habit/{habit_id}` | Delete/deactivate a habit |

### Progress Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/progress/log` | Log daily progress |
| `GET` | `/progress/{habit_id}` | Get habit's progress logs & streak |

### Analytics Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/stats/{habit_id}` | Get RL stats, action performance, avg reward |

## 🏗️ Architecture

### Clean Architecture Principles

```
app/
├── main.py                 # Application entry point
├── config.py              # Configuration settings
├── database.py            # Database initialization
├── dependencies.py        # Dependency injection
├── exceptions.py          # Custom exceptions & handlers
├── models/                # Database models (Beanie)
│   ├── users.py
│   ├── habits.py
│   ├── progress_logs.py
│   └── rl_stats.py
├── schemas/               # Request/Response schemas (Pydantic)
│   ├── responses.py       # Standard API responses
│   ├── user_schemas.py
│   ├── habit_schemas.py
│   ├── progress_schemas.py
│   └── stats_schemas.py
├── services/              # Business logic layer
│   ├── user_service.py
│   ├── habit_service.py
│   ├── progress_log_service.py
│   └── rl_stats_service.py
└── controllers/           # API endpoints/routers
    ├── user_controller.py
    ├── habit_controller.py
    ├── progress_controller.py
    └── analytics_controller.py
```

### Design Patterns

- **Dependency Injection**: Services injected via FastAPI's `Depends()`
- **Repository Pattern**: Service layer abstracts database operations
- **Standard Response Format**: All responses use `ApiResponse` wrapper
- **Global Exception Handling**: Consistent error responses across API

## 📦 Standard Response Format

### Success Response

```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {
    // Response data
  }
}
```

### Error Response

```json
{
  "success": false,
  "message": "Error message",
  "errors": [
    {
      "message": "Detailed error message",
      "field": "field_name",
      "code": "ERROR_CODE"
    }
  ]
}
```

## 🔧 Setup & Installation

### Prerequisites

- Python 3.9+
- MongoDB

### Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set environment variables:
   ```bash
   export MONGO_URI="mongodb://localhost:27017"
   export MONGO_DB_NAME="habit_agent"
   ```

4. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```

## 📚 API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Example Requests

### Create a User

```bash
curl -X POST "http://localhost:8000/api/v1/user/create" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com"
  }'
```

### Create a Habit

```bash
curl -X POST "http://localhost:8000/api/v1/habit/create" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "507f1f77bcf86cd799439011",
    "name": "Morning Workout",
    "goal": "Exercise 5 days a week",
    "time_preference": "morning",
    "category": "health"
  }'
```

### Log Progress

```bash
curl -X POST "http://localhost:8000/api/v1/progress/log" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "507f1f77bcf86cd799439011",
    "habit_id": "507f1f77bcf86cd799439012",
    "completed": true,
    "sentiment": "motivated",
    "notes": "Great workout session!"
  }'
```

## 🎯 Best Practices Implemented

1. **Separation of Concerns**: Controllers → Services → Models
2. **Type Safety**: Full Pydantic validation on requests/responses
3. **Error Handling**: Custom exceptions with proper HTTP status codes
4. **Logging**: Structured logging throughout the application
5. **Documentation**: Auto-generated OpenAPI/Swagger docs
6. **Consistency**: Standard response format for all endpoints
7. **Dependency Injection**: Clean, testable code structure

## 🔐 Error Codes

| Code | Description |
|------|-------------|
| `RESOURCE_NOT_FOUND` | Requested resource does not exist |
| `VALIDATION_ERROR` | Request validation failed |
| `DUPLICATE_RESOURCE` | Resource already exists |
| `DATABASE_ERROR` | Database operation failed |
| `INVALID_OPERATION` | Operation not allowed |
| `INTERNAL_ERROR` | Unexpected server error |

## 📈 Future Enhancements

- [ ] Authentication & Authorization (JWT)
- [ ] Rate limiting
- [ ] Caching layer (Redis)
- [ ] Pagination for list endpoints
- [ ] Filtering and sorting
- [ ] WebSocket support for real-time updates
- [ ] Advanced RL action performance tracking
- [ ] Export/Import functionality
- [ ] Notification system

## 🤝 Contributing

Contributions are welcome! Please follow the existing code structure and patterns.

## 📄 License

MIT License
