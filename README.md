# Billing Software Backend

A comprehensive billing software backend API built with FastAPI and PostgreSQL.

## 🐳 Containerization

This application is fully containerized using Docker and Docker Compose.

### Prerequisites

- Docker
- Docker Compose

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Billing-Software-Backend
   ```

2. **Start the application**
   ```bash
   # For production
   docker-compose up -d
   
   # For production with pgAdmin
   docker-compose --profile tools up -d
   ```

3. **Access the application**
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - pgAdmin: http://localhost:5050 (if using `--profile tools`)

### Available Commands

```bash
# Build Docker images
docker-compose build

# Start services
docker-compose up -d          # Production
docker-compose --profile tools up -d  # Production with pgAdmin

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Clean up
docker-compose down -v --remove-orphans

# Restart services
docker-compose restart

# Health check
curl -f http://localhost:8000/health

# Database backup
docker exec billing_postgres pg_dump -U billing_user billing_software > backup_$(date +%Y%m%d_%H%M%S).sql

# Database restore
docker exec -i billing_postgres psql -U billing_user billing_software < backup_file.sql
```

### Environment Configuration

Copy the example environment file and modify as needed:

```bash
cp env.example .env
```

Key environment variables:
- `DATABASE_URL`: PostgreSQL connection string
- `ENVIRONMENT`: Set to `development` or `production`
- `DEBUG`: Enable/disable debug mode

### Services

The application consists of the following services:

1. **API Service** (`billing_api`)
   - FastAPI application
   - Port: 8000
   - Health check endpoint: `/health`

2. **PostgreSQL Database** (`billing_postgres`)
   - Database: `billing_software`
   - User: `billing_user`
   - Password: `billing_password`
   - Port: 5432

3. **pgAdmin** (optional)
   - Database management interface
   - Email: `admin@billing.com`
   - Password: `admin123`
   - Port: 5050

4. **Redis** (optional)
   - Caching service
   - Port: 6379

### Environment Configuration

The application uses a single production-ready configuration that can be customized through environment variables.

### Database Management

#### Backup
```bash
docker exec billing_postgres pg_dump -U billing_user billing_software > backup_$(date +%Y%m%d_%H%M%S).sql
```

#### Restore
```bash
docker exec -i billing_postgres psql -U billing_user billing_software < backup_20231201_143022.sql
```

#### Access via pgAdmin
1. Start with `docker-compose --profile tools up -d`
2. Open http://localhost:5050
3. Login with `admin@billing.com` / `admin123`
4. Add server:
   - Host: `postgres`
   - Port: `5432`
   - Database: `billing_software`
   - Username: `billing_user`
   - Password: `billing_password`

### Troubleshooting

#### Check service status
```bash
docker-compose ps
```

#### View logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs api
docker-compose logs postgres
```

#### Restart services
```bash
docker-compose restart
```

#### Clean and rebuild
```bash
docker-compose down -v --remove-orphans
docker-compose build
docker-compose up -d
```

### Security Considerations

- Change default passwords in production
- Use environment variables for sensitive data
- Consider using Docker secrets for production
- Enable SSL/TLS for production deployments
- Regularly update base images

### Performance Optimization

- Use multi-stage builds for smaller images
- Implement proper caching strategies
- Monitor resource usage
- Consider using connection pooling
- Implement proper indexing strategies

## API Endpoints

- `GET /health` - Health check
- `GET /docs` - Interactive API documentation
- `GET /redoc` - Alternative API documentation

For detailed API documentation, visit http://localhost:8000/docs after starting the application.
