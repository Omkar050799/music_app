# Music Discovery App

Django REST API for music discovery with Spotify integration. Provides personalized song recommendations, tracks user interactions, and analytics.

## Features

- User registration and authentication
- Spotify API integration for music recommendations
- Async recommendation fetching with Celery
- Activity tracking (play, like, skip)
- Analytics dashboard with trends and user insights
- Redis caching for better performance

## What You'll Need

- Python 3.8+
- PostgreSQL 14+
- Redis 7+ (for Celery and caching)
- Docker & Docker Compose (optional)
- Spotify Developer account - [get credentials here](https://developer.spotify.com/dashboard)

## Quick Start with Docker

1. Clone the repo and navigate to the project:
   ```bash
   cd MusicDiscoveryApp
   ```

2. Create `.env` file:
   ```bash
   cp docker-compose.example.env .env
   ```

3. Update `.env` with your settings:
   ```bash
   # PostgreSQL
   DB_HOST=127.0.0.1
   DB_PORT=5432
   DB_NAME=music_app
   DB_USER=postgres
   DB_PASSWORD=Reset@123

   # Spotify API
   SPOTIFY_CLIENT_ID=your_spotify_client_id_here
   SPOTIFY_CLIENT_SECRET=your_spotify_client_secret_here

   # Redis
   CELERY_BROKER_URL=redis://127.0.0.1:6379/0
   CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
   REDIS_CACHE_URL=redis://127.0.0.1:6379/1
   ```

4. Make sure PostgreSQL and Redis are running:
   ```bash
   sudo systemctl status postgresql
   redis-cli ping
   ```

5. Create the database:
   ```bash
   sudo -u postgres psql
   CREATE DATABASE music_app;
   ALTER USER postgres WITH PASSWORD 'Reset@123';
   \q
   ```

6. Start everything:
   ```bash
   sudo docker-compose build
   sudo docker-compose up -d
   ```

7. Run migrations:
   ```bash
   sudo docker-compose exec music_app_api_live python manage.py migrate
   #run fixtures (Mandetory if first time)
   sudo docker-compose exec music_app_api_live python manage.py loaddata fixtures/demoprj.json 
   sudo docker-compose exec music_app_api_live python3 manage.py loaddata fixtures/oauth_provider.json


   ```

8. Set up periodic tasks (optional):
   ```bash
   sudo docker-compose exec music_app_api_live python manage.py setup_periodic_tasks
   ```

## Local Development

1. Create virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create `.env` file with the same variables as above

4. Set up PostgreSQL database:
   ```bash
   sudo -u postgres psql
   CREATE DATABASE music_app;
   ALTER USER postgres WITH PASSWORD 'Reset@123';
   \q
   ```

5. Run migrations:
   ```bash
   python manage.py migrate
   ```

6. Export Django settings:
   ```bash
   export DJANGO_SETTINGS_MODULE="musicprj.settings.local"
   ```

7. Load fixtures (mandatory if first time):
   ```bash
   python3 manage.py loaddata fixtures/demoprj.json 
   python3 manage.py loaddata fixtures/oauth_provider.json
   ```

8. Start Redis:
   ```bash
   redis-server
   ```

9. Start Celery worker (new terminal):
   ```bash
   celery -A musicprj worker --loglevel=info
   ```

10. Start Celery Beat (another terminal):
    ```bash
    celery -A musicprj beat --loglevel=info
    ```

11. Run the server:
    ```bash
    python manage.py runserver
    ```

## Environment Variables

| Variable | What it does | Default |
|----------|--------------|---------|
| `DB_HOST` | PostgreSQL host | `127.0.0.1` |
| `DB_PORT` | PostgreSQL port | `5432` |
| `DB_NAME` | Database name | `music_app` |
| `DB_USER` | Database user | `postgres` |
| `DB_PASSWORD` | Database password | `Reset@123` |
| `SPOTIFY_CLIENT_ID` | Spotify API Client ID | - |
| `SPOTIFY_CLIENT_SECRET` | Spotify API Client Secret | - |
| `CELERY_BROKER_URL` | Redis for Celery | `redis://localhost:6379/0` |
| `CELERY_RESULT_BACKEND` | Redis for results | `redis://localhost:6379/0` |
| `REDIS_CACHE_URL` | Redis for caching | `redis://127.0.0.1:6379/1` |

## Spotify API Setup

1. Head to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Grab your Client ID and Client Secret
4. Add them to `.env`

**Note**: The Recommendations API might return 404 for development apps. We've got a fallback that uses the Search API instead, so it'll still work.

## Running the App

### Docker

```bash
# Start everything
sudo docker-compose up -d

# View logs
sudo docker-compose logs -f music_app_api_live
sudo docker-compose logs -f music_app_worker_live

# Stop everything
sudo docker-compose down

# Rebuild after changes
sudo docker-compose build --no-cache
sudo docker-compose up -d
```

### Local

```bash
# Migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

#Export Django settings:
export DJANGO_SETTINGS_MODULE="musicprj.settings.local"

# Load fixtures (mandatory if first time):
python3 manage.py loaddata fixtures/demoprj.json 
python3 manage.py loaddata fixtures/oauth_provider.json

# Run server
python manage.py runserver
```

## API Usage

Base URL: `http://127.0.0.1:8000/api/v1/`

### Authentication

Most endpoints need OAuth2. Get a token by logging in:

```bash
POST /api/v1/login/
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

Use the `access_token` from the response in your requests:

```
Authorization: Bearer <access_token>
```

### Endpoints

#### Register User
```http
POST /api/v1/users/
Content-Type: application/json

{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "mobile": "1234567890",
  "username": "johndoe",
  "password": "securepassword123"
}
```
No auth required for registration.

#### Login
```http
POST /api/v1/login/
Content-Type: application/json

{
  "username": "johndoe",
  "password": "securepassword123"
}
```

#### Logout
```http
POST /api/v1/logout/
Authorization: Bearer <access_token>
```

#### Get User Profile
```http
GET /api/v1/users/{user_id}/
Authorization: Bearer <access_token>
```

#### Update User Profile
```http
PUT /api/v1/users/{user_id}/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "first_name": "John",
  "last_name": "Updated",
  "email": "john.updated@example.com"
}
```

#### Refresh Recommendations
```http
POST /api/v1/recommendations/{user_id}/refresh/
Authorization: Bearer <access_token>
```
Returns immediately. Recommendations are fetched in the background.

#### Get Recommendations
```http
GET /api/v1/recommendations/{user_id}/
Authorization: Bearer <access_token>
```

Query params: `page` (default: 1), `limit` (default: 10)

Response:
```json
{
  "message": ["Ok"],
  "code": 200,
  "success": true,
  "data": [
    {
      "id": 1,
      "user_id": 1,
      "song_id": "track_123",
      "song_name": "Song Name",
      "artist_name": "Artist Name",
      "genre": "pop",
      "spotify_id": "4iV5W9uYEdYUVa79Axb7Rh",
      "is_refreshed": true,
      "refreshed_at": "2025-01-19T10:30:00Z"
    }
  ],
  "paginator": {
    "total_count": 20,
    "total_pages": 2,
    "current_page": 1,
    "limit": 10
  }
}
```

#### Record Activity
```http
POST /api/v1/activity/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "user_id": 1,
  "song_id": "track_123",
  "song_name": "Song Name",
  "artist_name": "Artist Name",
  "interaction_type": 1
}
```

Interaction types: `1` = play, `2` = like, `3` = skip

#### Analytics Summary
```http
GET /api/v1/analytics/summary/
Authorization: Bearer <access_token>
```

#### Trending Genres/Artists
```http
GET /api/v1/analytics/trends/
Authorization: Bearer <access_token>
```

#### User Analytics
```http
GET /api/v1/analytics/user/{user_id}/
Authorization: Bearer <access_token>
```

Returns user-specific stats including favorite genres (from recommendations) and favorite artists (from activities).

### Response Format

All responses look like this:
```json
{
  "message": ["Ok"],
  "code": 200,
  "success": true,
  "data": {},
  "paginator": {}  // Only for paginated responses
}
```

Errors:
```json
{
  "message": ["Error message"],
  "code": 400,
  "success": false,
  "data": null
}
```

### Postman Collection

There's a Postman collection at `Music_Discovery_App.postman_collection.json` you can import for testing.

## How It Works

### User Preferences

We don't store preferences directly in the User model. Instead:
- **Genres** come from `Recommendation` records
- **Artists** come from `Activity` records

This way preferences evolve based on what users actually do.

### Recommendations

- Generated from genres in existing recommendations
- Defaults to pop/rock if user has no recommendations yet
- Fetched asynchronously via Celery
- Cached in Redis for 24 hours
- Cache gets cleared when you trigger a refresh

### Caching

- Recommendations cached for 24 hours
- Redis DB 1 for cache (DB 0 is for Celery)
- Cache invalidated on refresh

### Periodic Tasks

Recommendations refresh automatically every 24 hours for all active users using Celery Beat.

## Known Limitations

1. **Spotify API**: Development apps might get 404 on Recommendations endpoint. We fall back to Search API, but results might be less personalized. Rate limits apply.

2. **Recommendations**: Based on genres from existing recommendations, not ML. Quality depends on Spotify API.

3. **Caching**: Manual invalidation only. No auto-warming for new users.

4. **Scalability**: Workers process sequentially. No load balancing. Scale Redis and PostgreSQL separately for production.

5. **Data**: Activities can reference songs not in recommendations. No validation that songs exist in Spotify. Some genres might be missing.

6. **Errors**: Spotify failures are logged but might not be user-friendly. Network issues can cause silent failures. Retries happen 3 times with 60s intervals.

7. **Analytics**: Computed on-demand, might be slow for large datasets. No pre-aggregation. Simple count-based trending.

8. **Security**: Min password length is 6. No rate limiting. No DDoS protection.

## Troubleshooting

### Database connection fails

If you see `password authentication failed for user "postgres"`:

```bash
sudo -u postgres psql
ALTER USER postgres WITH PASSWORD 'Reset@123';
\q
```

### Celery worker not responding

```bash
# Check Redis
redis-cli ping

# Start worker
celery -A musicprj worker --loglevel=info
```

### Spotify API 404

This is normal for dev apps. The fallback kicks in automatically. Just make sure your credentials in `.env` are correct.

### Docker container keeps restarting

```bash
# Check logs
sudo docker-compose logs music_app_api_live

# Test DB connection
sudo docker-compose exec music_app_api_live python manage.py check --database default
```

### Tables missing

```bash
# Run migrations
sudo docker-compose exec music_app_api_live python manage.py migrate
# or locally
python manage.py migrate
```

### Cache not working

```bash
# Test Redis
redis-cli ping

# Check Docker services
sudo docker-compose ps
```

## Useful Links

- [Django Docs](https://docs.djangoproject.com/)
- [DRF Docs](https://www.django-rest-framework.org/)
- [Celery Docs](https://docs.celeryproject.org/)
- [Spotify Web API](https://developer.spotify.com/documentation/web-api)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
