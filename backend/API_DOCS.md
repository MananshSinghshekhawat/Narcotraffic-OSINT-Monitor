# Narcotraffic OSINT Monitor API Documentation

## Authentication Endpoints

### JWT Token Authentication
- `POST /api/token/` - Obtain JWT access and refresh tokens
- `POST /api/token/refresh/` - Refresh access token using refresh token

### User Management
- `POST /api/auth/signup/` - Register a new user
- `POST /api/auth/login/` - Login and get user info
- `GET /api/auth/user/` - Get current user info (requires authentication)

### Role-based Access
- `GET /api/auth/admin-only/` - Admin-only endpoint (requires admin role)
- `GET /api/auth/analyst-only/` - Analyst-only endpoint (requires analyst role)

## OSINT Monitor Endpoints

### Accounts
- `GET /api/osint/accounts/` - List all accounts (filterable by platform, risk level)
- `GET /api/osint/accounts/{id}/` - Get account details

### Alerts
- `GET /api/osint/alerts/` - List all alerts (filterable by status, account)
- `POST /api/osint/alerts/create/` - Create a new alert

### Cases
- `GET /api/osint/cases/` - List all cases (filterable by status, owner, account)
- `GET /api/osint/cases/{id}/` - Get case details
- `POST /api/osint/cases/create/` - Create a new case
- `PUT /api/osint/cases/{id}/update/` - Update a case

### Network
- `GET /api/osint/network-connections/` - List network connections (filterable by type, accounts)
- `GET /api/osint/network-graph/` - Get network graph data for visualization (filterable by risk, platform, date)

### Dashboard
- `GET /api/osint/dashboard-stats/` - Get dashboard statistics

## Authentication
All endpoints except authentication endpoints require JWT authentication. Include the access token in the Authorization header as: `Authorization: Bearer <access_token>`

## Role-based Access
- Admin users have access to all endpoints
- Analyst users have limited access based on permissions

## Mock Authentication
- For admin role: use email containing 'admin@' (e.g., admin@company.com)
- For analyst role: use any other email address