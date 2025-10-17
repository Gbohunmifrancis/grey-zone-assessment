# Crypto Portfolio Management API

A complete Django REST Framework application for managing cryptocurrency portfolios with live price tracking via the CoinGecko API.

## Features

- **User Registration & JWT Authentication**: Secure token-based authentication using Simple JWT
- **Portfolio Management**: Each user gets a dedicated portfolio automatically created upon registration
- **Asset Tracking**: Add, update, and remove cryptocurrency assets with real-time price data
- **Live Price Integration**: Fetches current cryptocurrency prices from CoinGecko API
- **Portfolio Valuation**: Automatically calculates total portfolio value in USD
- **Interactive API Documentation**: Swagger UI and ReDoc for easy API exploration and testing

## Technology Stack

- **Backend**: Django 4.2.7
- **API Framework**: Django REST Framework 3.14.0
- **Authentication**: djangorestframework-simplejwt 5.3.0
- **API Documentation**: drf-yasg 1.21.7 (Swagger/OpenAPI)
- **External API**: CoinGecko API (no API key required)
- **Database**: SQLite (Django default)
- **HTTP Client**: requests 2.31.0

## Project Structure

```
grey-zone-assessment/
├── core/                  # Django project settings
│   ├── __init__.py
│   ├── settings.py       # Project configuration
│   ├── urls.py           # Main URL routing
│   ├── asgi.py
│   └── wsgi.py
├── api/                   # Main application
│   ├── models.py         # Portfolio and Asset models
│   ├── serializers.py    # DRF serializers
│   ├── views.py          # API endpoints
│   ├── urls.py           # API routing
│   ├── admin.py          # Admin panel configuration
│   └── tests.py
├── manage.py             # Django management script
├── requirements.txt      # Python dependencies
└── README.md
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step 1: Clone or Navigate to Project Directory
```powershell
cd "c:\Users\************\*****\PROJECTS\grey-zone-assessment"
```

### Step 2: Create Virtual Environment (Recommended)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Run Database Migrations
```powershell
python manage.py makemigrations
python manage.py migrate
```

### Step 5: Create Superuser (Optional - for Admin Panel Access)
```powershell
python manage.py createsuperuser
```

### Step 6: Start Development Server
```powershell
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`

## 📚 Interactive API Documentation

After starting the server, you can access interactive API documentation:

### Swagger UI (Recommended)
- **URL**: `http://127.0.0.1:8000/swagger/`
- **Features**: 
  - Interactive API explorer
  - Test endpoints directly from the browser
  - Built-in authentication support
  - Request/response examples

### ReDoc (Alternative)
- **URL**: `http://127.0.0.1:8000/redoc/`
- **Features**:
  - Clean, modern documentation interface
  - Better for reading and reference
  - Three-panel responsive layout

### OpenAPI Schema
- **JSON**: `http://127.0.0.1:8000/swagger.json`
- **YAML**: `http://127.0.0.1:8000/swagger.yaml`

### How to Use Swagger UI:
1. Visit `http://127.0.0.1:8000/swagger/`
2. Register a user using the `/api/register/` endpoint
3. Get your JWT token from `/api/token/`
4. Click the **"Authorize"** button (🔓 icon) at the top
5. Enter: `Bearer <your_access_token>` (replace with your actual token)
6. Click "Authorize" - now you can test all authenticated endpoints!

## API Endpoints

### Authentication Endpoints

#### 1. User Registration
- **URL**: `/api/register/`
- **Method**: `POST`
- **Permission**: Public (AllowAny)
- **Description**: Create a new user account. Automatically creates a portfolio for the user.
- **Request Body**:
```json
{
    "username": "johndoe",
    "password": "securepassword123",
    "email": "john@example.com"
}
}
```
- **Response** (201 Created):
```json
{
    "user": {
        "id": 1,
        "username": "johndoe",
        "email": "john@example.com"
    },
    "message": "User registered successfully. Portfolio created."
}
```

#### 2. Obtain JWT Token
- **URL**: `/api/token/`
- **Method**: `POST`
- **Permission**: Public (AllowAny)
- **Description**: Get access and refresh tokens for authentication
- **Request Body**:
```json
{
    "username": "johndoe",
    "password": "securepassword123"
}
```
- **Response** (200 OK):
```json
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### 3. Refresh JWT Token
- **URL**: `/api/token/refresh/`
- **Method**: `POST`
- **Permission**: Public (AllowAny)
- **Description**: Get a new access token using refresh token
- **Request Body**:
```json
{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```
- **Response** (200 OK):
```json
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Portfolio Endpoints

#### 4. Get Portfolio with Live Prices
- **URL**: `/api/portfolio/`
- **Method**: `GET`
- **Permission**: Authenticated users only
- **Description**: Retrieve user's portfolio with live cryptocurrency prices from CoinGecko
- **Headers**:
```
Authorization: Bearer <access_token>
```
- **Response** (200 OK):
```json
{
    "portfolio": {
        "id": 1,
        "user": "johndoe",
        "name": "johndoe's Portfolio",
        "created_at": "2025-10-17T10:30:00Z",
        "assets": [
            {
                "id": 1,
                "portfolio": 1,
                "coingecko_id": "bitcoin",
                "symbol": "BTC",
                "quantity": "0.50000000"
            },
            {
                "id": 2,
                "portfolio": 1,
                "coingecko_id": "ethereum",
                "symbol": "ETH",
                "quantity": "2.00000000"
            }
        ]
    },
    "total_portfolio_value": 35000.50,
    "currency": "usd",
    "assets_with_prices": [
        {
            "id": 1,
            "coingecko_id": "bitcoin",
            "symbol": "BTC",
            "quantity": "0.50000000",
            "current_price_usd": 30000,
            "total_value_usd": 15000.0
        },
        {
            "id": 2,
            "coingecko_id": "ethereum",
            "symbol": "ETH",
            "quantity": "2.00000000",
            "current_price_usd": 2000,
            "total_value_usd": 4000.0
        }
    ],
    "price_data": {
        "bitcoin": {"usd": 30000},
        "ethereum": {"usd": 2000}
    }
}
```

#### 5. Update Portfolio
- **URL**: `/api/portfolio/`
- **Method**: `PUT` or `PATCH`
- **Permission**: Authenticated users only
- **Description**: Update portfolio details (e.g., name)
- **Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```
- **Request Body**:
```json
{
    "name": "My Crypto Holdings"
}
```
- **Response** (200 OK):
```json
{
    "id": 1,
    "user": "johndoe",
    "name": "My Crypto Holdings",
    "created_at": "2025-10-17T10:30:00Z",
    "assets": [...]
}
```

### Asset Endpoints

#### 6. List All Assets
- **URL**: `/api/portfolio/assets/`
- **Method**: `GET`
- **Permission**: Authenticated users only
- **Description**: List all assets in user's portfolio
- **Headers**:
```
Authorization: Bearer <access_token>
```
- **Response** (200 OK):
```json
[
    {
        "id": 1,
        "portfolio": 1,
        "coingecko_id": "bitcoin",
        "symbol": "BTC",
        "quantity": "0.50000000"
    },
    {
        "id": 2,
        "portfolio": 1,
        "coingecko_id": "ethereum",
        "symbol": "ETH",
        "quantity": "2.00000000"
    }
]
```

#### 7. Add New Asset
- **URL**: `/api/portfolio/assets/`
- **Method**: `POST`
- **Permission**: Authenticated users only
- **Description**: Add a new cryptocurrency asset to portfolio
- **Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```
- **Request Body**:
```json
{
    "coingecko_id": "bitcoin",
    "symbol": "BTC",
    "quantity": "0.5"
}
```
- **Response** (201 Created):
```json
{
    "id": 1,
    "portfolio": 1,
    "coingecko_id": "bitcoin",
    "symbol": "BTC",
    "quantity": "0.50000000"
}
```

#### 8. Get Asset Details
- **URL**: `/api/portfolio/assets/<id>/`
- **Method**: `GET`
- **Permission**: Authenticated users only (own assets only)
- **Description**: Retrieve details of a specific asset
- **Headers**:
```
Authorization: Bearer <access_token>
```
- **Response** (200 OK):
```json
{
    "id": 1,
    "portfolio": 1,
    "coingecko_id": "bitcoin",
    "symbol": "BTC",
    "quantity": "0.50000000"
}
```

#### 9. Update Asset
- **URL**: `/api/portfolio/assets/<id>/`
- **Method**: `PUT` or `PATCH`
- **Permission**: Authenticated users only (own assets only)
- **Description**: Update an existing asset's details
- **Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```
- **Request Body**:
```json
{
    "quantity": "1.5"
}
```
- **Response** (200 OK):
```json
{
    "id": 1,
    "portfolio": 1,
    "coingecko_id": "bitcoin",
    "symbol": "BTC",
    "quantity": "1.50000000"
}
```

#### 10. Delete Asset
- **URL**: `/api/portfolio/assets/<id>/`
- **Method**: `DELETE`
- **Permission**: Authenticated users only (own assets only)
- **Description**: Remove an asset from portfolio
- **Headers**:
```
Authorization: Bearer <access_token>
```
- **Response** (204 No Content)

## Finding CoinGecko IDs

To add assets, you need the CoinGecko ID for each cryptocurrency:

- **Bitcoin**: `bitcoin`
- **Ethereum**: `ethereum`
- **Cardano**: `cardano`
- **Solana**: `solana`
- **Polkadot**: `polkadot`

For other cryptocurrencies, visit: https://api.coingecko.com/api/v3/coins/list

## Example Usage with cURL

### Register a User
```bash
curl -X POST http://127.0.0.1:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'
```

### Get Access Token
```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'
```

### Add an Asset
```bash
curl -X POST http://127.0.0.1:8000/api/portfolio/assets/ \
  -H "Authorization: Bearer <your_access_token>" \
  -H "Content-Type: application/json" \
  -d '{"coingecko_id": "bitcoin", "symbol": "BTC", "quantity": "0.5"}'
```

### Get Portfolio with Live Prices
```bash
curl -X GET http://127.0.0.1:8000/api/portfolio/ \
  -H "Authorization: Bearer <your_access_token>"
```

## Admin Panel

Access the Django admin panel at `http://127.0.0.1:8000/admin/` to manage users, portfolios, and assets directly.

## Security Notes

- The `SECRET_KEY` in `settings.py` is for development only. Generate a new one for production.
- JWT tokens expire after 60 minutes by default.
- Always use HTTPS in production.
- Set `DEBUG = False` in production.

## Error Handling

The API includes robust error handling:
- CoinGecko API failures return portfolio data without live prices
- Invalid authentication returns 401 Unauthorized
- Invalid data returns 400 Bad Request with detailed error messages
- Unauthorized access to other users' data returns 404 Not Found

## Future Enhancements

- Historical price tracking
- Portfolio performance analytics
- Multiple portfolios per user
- Transaction history
- Price alerts and notifications
- Support for additional fiat currencies

## License

This project is created for educational purposes.

## Author

Built as part of a Django REST Framework assessment project.
