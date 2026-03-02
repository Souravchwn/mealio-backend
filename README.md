# 🍽️ Mealio Backend

**Mealio** is a mobile-first, open-source platform for mess management, targeting students and shared-living communities in Bangladesh and India.

## 🚀 Features

- **User Authentication**: Email verification + JWT
- **Mess Management**: Create/join mess, manage members
- **Meal Attendance**: Mark lunch/dinner with admin override
- **Expense Management**: Add expenses with auto-split and monthly balance
- **Duty Rotation**: Fair rotation system with admin override
- **Inventory & Shopping**: Track items with low-stock alerts
- **Dashboard**: Comprehensive summary with calendar and panels
- **Meal Rate Calculation**: Automatic calculation (total expense ÷ total meals)
- **Webhook Integration**: Telegram/Discord notifications (optional)

## 📋 Tech Stack

- **Framework**: FastAPI 0.109.0
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT (JSON Web Tokens)
- **Email**: SMTP with async support
- **Testing**: Pytest with async support
- **Deployment**: Docker + Docker Compose

## 🏗️ Project Structure

```
mealio-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration management
│   ├── database.py             # Database connection
│   ├── dependencies.py         # Dependency injection
│   │
│   ├── models/                 # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── mess.py
│   │   ├── meal.py
│   │   ├── expense.py
│   │   ├── duty.py
│   │   └── inventory.py
│   │
│   ├── schemas/                # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── mess.py
│   │   ├── meal.py
│   │   ├── expense.py
│   │   ├── duty.py
│   │   └── inventory.py
│   │
│   ├── api/                    # API routes
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── mess.py
│   │   │   ├── meals.py
│   │   │   ├── expenses.py
│   │   │   ├── duties.py
│   │   │   ├── inventory.py
│   │   │   └── dashboard.py
│   │
│   ├── core/                   # Core functionality
│   │   ├── __init__.py
│   │   ├── security.py         # JWT, password hashing
│   │   ├── email.py            # Email service
│   │   ├── webhooks.py         # Webhook notifications
│   │   └── utils.py            # Utility functions
│   │
│   ├── middleware/             # Custom middleware
│   │   ├── __init__.py
│   │   ├── logging.py
│   │   └── rate_limit.py
│   │
│   └── services/               # Business logic
│       ├── __init__.py
│       ├── user_service.py
│       ├── mess_service.py
│       ├── meal_service.py
│       ├── expense_service.py
│       ├── duty_service.py
│       └── inventory_service.py
│
├── alembic/                    # Database migrations
│   ├── versions/
│   └── env.py
│
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_mess.py
│   └── test_meals.py
│
├── .env.example                # Environment variables template
├── .gitignore
├── alembic.ini                 # Alembic configuration
├── docker-compose.yml          # Docker services
├── Dockerfile                  # Docker image
├── requirements.txt            # Python dependencies
├── SRS.md                      # Software Requirements Specification
└── README.md                   # This file
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Docker & Docker Compose (optional)

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/mealio-backend.git
   cd mealio-backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Setup PostgreSQL database**
   ```bash
   createdb mealio_db
   ```

6. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

7. **Start the development server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

8. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Run migrations**
   ```bash
   docker-compose exec api alembic upgrade head
   ```

3. **Access the API**
   - API: http://localhost:8000

## 📚 API Documentation

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/verify-email` - Verify email
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/forgot-password` - Request password reset
- `POST /api/v1/auth/reset-password` - Reset password

### Mess Management
- `POST /api/v1/mess` - Create new mess
- `GET /api/v1/mess/{mess_id}` - Get mess details
- `PUT /api/v1/mess/{mess_id}` - Update mess
- `POST /api/v1/mess/{mess_id}/join` - Join mess
- `POST /api/v1/mess/{mess_id}/members` - Add member (admin)
- `DELETE /api/v1/mess/{mess_id}/members/{user_id}` - Remove member (admin)
- `GET /api/v1/mess/{mess_id}/members` - List members

### Meal Attendance
- `POST /api/v1/meals/attendance` - Mark attendance
- `GET /api/v1/meals/attendance` - Get attendance history
- `PUT /api/v1/meals/attendance/{id}` - Override attendance (admin)
- `GET /api/v1/meals/summary` - Get meal summary

### Expenses
- `POST /api/v1/expenses` - Add expense
- `GET /api/v1/expenses` - List expenses
- `GET /api/v1/expenses/balance` - Get monthly balance
- `GET /api/v1/expenses/rate` - Get meal rate

### Duty Rotation
- `GET /api/v1/duties` - Get duty schedule
- `POST /api/v1/duties/rotate` - Rotate duties (admin)
- `PUT /api/v1/duties/{id}` - Override duty (admin)

### Inventory
- `POST /api/v1/inventory` - Add inventory item
- `GET /api/v1/inventory` - List inventory
- `PUT /api/v1/inventory/{id}` - Update inventory
- `DELETE /api/v1/inventory/{id}` - Remove inventory
- `GET /api/v1/inventory/low-stock` - Get low-stock items

### Dashboard
- `GET /api/v1/dashboard/summary` - Get dashboard summary
- `GET /api/v1/dashboard/calendar` - Get calendar data

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

## 🔒 Security

- JWT-based authentication
- Bcrypt password hashing
- Email verification required
- Role-based access control (Admin/Member)
- CORS protection
- Rate limiting
- SQL injection prevention (SQLAlchemy ORM)

## 📊 Performance

- P95 API latency: ≤150ms
- Concurrent users: 500-1000
- Stateless backend (horizontally scalable)
- Database connection pooling
- Query optimization with indexes

## 🔔 Webhooks

Configure webhook notifications for:
- New member joins
- Expense added
- Duty rotation
- Low stock alerts

Supported platforms:
- Telegram
- Discord

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is open-source and available under the MIT License.

## 👥 Authors

- Your Name - Initial work

## 🙏 Acknowledgments

- FastAPI for the amazing framework
- SQLAlchemy for ORM
- All contributors

## 📞 Support

For support, email support@mealio.app or open an issue on GitHub.

---

Made with ❤️ for students and shared-living communities
