# Configuration & Deployment Guide

## 🔧 Configuration Files

### Backend Configuration (app.py)

#### Change Port
```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)  # Change 5000 to 5001
```

#### Database Location
```python
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "bank_queue.db")}'
```

#### Debug Mode
```python
app.run(debug=True)   # Development mode
app.run(debug=False)  # Production mode
```

#### CORS Settings
```python
CORS(app)  # Allow all origins (change for production)
```

### Frontend Configuration (script.js)

#### API URL
```javascript
const API_URL = 'http://localhost:5000/api';
// Change to: 'http://yourdomain.com/api' for production
```

#### Auto-Refresh Interval
```javascript
setInterval(refreshQueue, 2000);  // 2000ms = 2 seconds
```

#### Alert Duration
```javascript
setTimeout(() => { alert.remove(); }, 3000);  // 3 seconds
```

---

## 🌐 Different Environment Setups

### Development Setup (Windows)

#### Terminal 1 - Backend
```powershell
cd backend
python -m venv venv              # Create virtual environment (first time)
.\venv\Scripts\Activate          # Activate environment
pip install -r requirements.txt
python app.py
```

#### Terminal 2 - Frontend
```powershell
cd frontend
python -m http.server 8000
```

#### Terminal 3 - Database Management (Optional)
```powershell
cd backend
python
>>> from app import db, Token, QueueLog
>>> db.session.query(Token).count()  # Count tokens
```

---

### Development Setup (macOS/Linux)

#### Terminal 1 - Backend
```bash
cd backend
python3 -m venv venv              # Create virtual environment
source venv/bin/activate          # Activate environment
pip install -r requirements.txt
python3 app.py
```

#### Terminal 2 - Frontend
```bash
cd frontend
python3 -m http.server 8000
```

---

### Production Setup (Linux Server)

#### Install Dependencies
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv nginx
```

#### Setup Application
```bash
cd /var/www/bank-queue
git clone <repository>
cd backend

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn

# Make app.py production-ready
# Change: app.run(debug=False, host='127.0.0.1')
```

#### Gunicorn Setup
```bash
# Install Gunicorn
pip install gunicorn

# Create systemd service file
sudo nano /etc/systemd/system/bank-queue.service
```

```ini
[Unit]
Description=Bank Queue System
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/bank-queue/backend
ExecStart=/var/www/bank-queue/backend/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 app:app
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

#### Nginx Configuration
```bash
sudo nano /etc/nginx/sites-available/bank-queue
```

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    # Frontend
    location / {
        root /var/www/bank-queue/frontend;
        try_files $uri $uri/ /index.html;
    }

    # API Backend
    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### Enable and Start Services
```bash
sudo systemctl enable bank-queue
sudo systemctl start bank-queue
sudo systemctl restart nginx
```

---

### Docker Deployment

#### Dockerfile for Backend
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

ENV FLASK_APP=app.py
ENV FLASK_ENV=production

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

#### docker-compose.yml
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    volumes:
      - ./backend:/app
    environment:
      FLASK_ENV: production

  frontend:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./frontend:/usr/share/nginx/html
    depends_on:
      - backend
```

#### Run Docker
```bash
docker-compose up -d
```

---

## 🗄️ Database Configuration

### SQLite (Current - Development)
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bank_queue.db'
```

### PostgreSQL (Production)
```bash
# Install PostgreSQL
pip install psycopg2-binary

# Connection string
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@localhost/bank_queue'
```

### MySQL (Alternative)
```bash
# Install MySQL
pip install mysql-connector-python

# Connection string
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://user:password@localhost/bank_queue'
```

---

## 🔐 Security Configuration

### Enable HTTPS (Production)

#### Using Let's Encrypt with Nginx
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

#### Flask Security Settings
```python
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
```

### CORS Configuration (Production)
```python
from flask_cors import CORS

# Restrict CORS to specific domain
CORS(app, resources={
    r"/api/*": {
        "origins": "https://yourdomain.com",
        "methods": ["GET", "POST", "DELETE"]
    }
})
```

### Rate Limiting
```bash
pip install Flask-Limiter
```

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/tokens', methods=['GET'])
@limiter.limit("10 per minute")
def get_all_tokens():
    # ...
```

---

## 📊 Monitoring & Logging

### File-Based Logging
```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('queue_system.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

### Request/Response Logging
```python
@app.before_request
def log_request():
    app.logger.info(f"Request: {request.method} {request.path}")

@app.after_request
def log_response(response):
    app.logger.info(f"Response: {response.status}")
    return response
```

### Error Tracking
```python
import traceback

@app.errorhandler(Exception)
def handle_exception(e):
    app.logger.error(f"Exception: {str(e)}\n{traceback.format_exc()}")
    return jsonify({'error': 'Internal Server Error'}), 500
```

---

## 🔄 Backup Configuration

### Automated Database Backup (Linux)
```bash
#!/bin/bash
# save as: /home/user/backup_queue.sh

BACKUP_DIR="/backups/bank_queue"
DB_FILE="/var/www/bank-queue/backend/bank_queue.db"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
cp $DB_FILE $BACKUP_DIR/bank_queue_$DATE.db

# Keep only last 30 backups
find $BACKUP_DIR -name "*.db" -mtime +30 -delete
```

#### Cron Schedule
```bash
# Run daily at 2 AM
0 2 * * * /home/user/backup_queue.sh

# Run every 6 hours
0 */6 * * * /home/user/backup_queue.sh
```

---

## ⚡ Performance Optimization

### Database Indexing
```python
class Token(db.Model):
    token_number = db.Column(db.Integer, unique=True, index=True)
    status = db.Column(db.String(20), index=True)
    created_at = db.Column(db.DateTime, index=True)
```

### Query Optimization
```python
# Avoid N+1 queries
tokens = Token.query.filter(Token.status == 'waiting').limit(100).all()

# Use pagination
page = request.args.get('page', 1, type=int)
tokens = Token.query.paginate(page=page, per_page=50)
```

### Caching
```bash
pip install Flask-Caching
```

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/stats')
@cache.cached(timeout=60)  # Cache for 60 seconds
def get_statistics():
    # ...
```

---

## 🧪 Testing Configuration

### Unit Tests
```python
# test_app.py
import unittest
from app import app, db, Token

class TestQueue(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = app.test_client()
        db.create_all()

    def test_create_token(self):
        response = self.app.post('/api/tokens', json={
            'customer_name': 'Test User',
            'service_type': 'deposits'
        })
        assert response.status_code == 201

if __name__ == '__main__':
    unittest.main()
```

#### Run Tests
```bash
python -m unittest test_app.py
```

---

## 🚀 Deployment Checklist

- [ ] Change `debug=False` in app.py
- [ ] Update API_URL in script.js to production domain
- [ ] Configure HTTPS/SSL
- [ ] Set up database backups
- [ ] Configure logging
- [ ] Enable monitoring
- [ ] Set up error alerts
- [ ] Configure CDN for static files
- [ ] Load test the system
- [ ] Document deployment process
- [ ] Set up rollback procedure
- [ ] Configure auto-scaling (if cloud)

---

## 🎯 Environment Variables

Create `.env` file in backend:
```
FLASK_ENV=production
FLASK_DEBUG=False
DATABASE_URL=sqlite:///bank_queue.db
SECRET_KEY=your_secret_key_here
API_CORS_ORIGINS=https://yourdomain.com
LOG_LEVEL=INFO
```

Load in app.py:
```python
from dotenv import load_dotenv
import os

load_dotenv()

app.config['ENV'] = os.getenv('FLASK_ENV', 'development')
app.config['DEBUG'] = os.getenv('FLASK_DEBUG', False)
```

---

## 📞 Support & Troubleshooting

| Issue | Configuration |
|-------|---------------|
| High memory usage | Reduce auto-refresh rate |
| Slow database | Add indexes, migrate to PostgreSQL |
| CORS errors | Update CORS_ORIGINS |
| Port conflicts | Change port in app.py |
| Connection timeouts | Increase proxy timeout in nginx |

---

**Last Updated:** November 11, 2025
**Version:** 1.0.0
