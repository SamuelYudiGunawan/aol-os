# Pour Your Mind 🧠

A beautiful platform to share your thoughts and connect with others.

## 🎨 Tech Stack

- **Backend**: Django + PostgreSQL (production) / SQLite (development)
- **Frontend**: SvelteKit

## 🚀 Local Development

### Prerequisites

- **Docker** (recommended) - Docker Desktop or Docker Engine
- **Docker Compose** - Usually included with Docker Desktop
- OR **Manual Setup**:
  - Python 3.10+
  - Node.js 18+
  - pip & npm

## 🐳 Running with Docker (Recommended)

### Quick Start

The easiest way to run the project is using Docker Compose. Choose one of the configurations below:

#### Option 1: Version B - Multi-worker with Monitoring (Recommended)

This configuration includes Prometheus and Grafana for monitoring and performance analysis:

```bash
# Start all services (backend, frontend, database, monitoring)
docker-compose -f docker-compose.monitoring.yml up -d

# View logs
docker-compose -f docker-compose.monitoring.yml logs -f

# Stop all services
docker-compose -f docker-compose.monitoring.yml down
```

**Access Points:**

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin/admin)
- Django Metrics: http://localhost:8000/metrics

**Configuration:**

- 2 worker processes
- 4 threads per worker (8 concurrent requests)
- Full monitoring stack (Prometheus, Grafana, Node Exporter, cAdvisor)

#### Option 2: Version A - Single-worker Baseline

This is a baseline configuration for performance comparison (single worker, single thread):

```bash
# Start services
docker-compose -f docker-compose.version-a.yml up -d

# View logs
docker-compose -f docker-compose.version-a.yml logs -f

# Stop services
docker-compose -f docker-compose.version-a.yml down
```

**Access Points:**

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api
- Django Metrics: http://localhost:8000/metrics

**Configuration:**

- 1 worker process
- 1 thread (sequential request processing)
- No monitoring stack

### Docker Commands

```bash
# Rebuild containers after code changes
docker-compose -f docker-compose.monitoring.yml up -d --build

# Restart a specific service
docker-compose -f docker-compose.monitoring.yml restart backend

# View logs for a specific service
docker-compose -f docker-compose.monitoring.yml logs -f backend

# Execute commands inside a container
docker-compose -f docker-compose.monitoring.yml exec backend python manage.py migrate
docker-compose -f docker-compose.monitoring.yml exec backend python manage.py createsuperuser

# Stop and remove containers (keeps volumes)
docker-compose -f docker-compose.monitoring.yml down

# Stop and remove containers + volumes (clean slate)
docker-compose -f docker-compose.monitoring.yml down -v
```

### Manual Setup (Without Docker)

### Backend Setup (Manual)

```bash
cd pym_be

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Start server
python manage.py runserver
```

Backend runs on: `http://localhost:8000`

### Frontend Setup (Manual)

```bash
cd pym_fe

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend runs on: `http://localhost:5173`

---
