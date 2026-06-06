# Smart Logistics & Fleet Intelligence Platform

An industry-grade logistics and fleet management platform simulating real-world operations for delivery companies. Built as a comprehensive full-stack application featuring real-time tracking, role-based access control, and analytics dashboards.

## Features

- **Role-Based Access Control**: Separate portals for Admin dispatchers and delivery Drivers.
- **Real-Time GPS Tracking**: WebSockets and Leaflet.js provide a live map of all active vehicles.
- **Fleet Management**: Register, assign, and monitor delivery vehicles.
- **Shipment Lifecycle**: Track packages from dispatch to delivery.
- **Analytics Dashboard**: Aggregated metrics and visualizations using Recharts.

## Tech Stack

**Backend**:
- Python 3.11
- FastAPI
- SQLAlchemy (Async)
- PostgreSQL (or SQLite for local dev)
- Alembic
- WebSockets
- JWT Authentication

**Frontend**:
- React 18
- Vite
- Tailwind CSS
- React Router DOM
- React Leaflet
- Axios

## Local Development

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Run Alembic migrations to setup the database (SQLite by default):
   ```bash
   alembic upgrade head
   ```
4. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```

## Docker Deployment

To spin up the entire stack using Docker Compose:

```bash
docker compose up --build -d
```
