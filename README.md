# Bank Token Queue System

A complete web-based token queue management system for banks. This system allows customers to get tokens, view their position in the queue, and enables staff to manage the queue efficiently.

## Features

### Customer Features
- 🎫 Get a unique token number
- 🔍 View current position in queue
- 📊 See queue statistics (current serving, total waiting, average wait time)
- ❌ Cancel token if needed
- 📱 Responsive mobile-friendly design

### Staff Features
- 🔔 Call next token from queue
- ⏭️ Skip current token and move to next
- 📈 View daily statistics (served, skipped, pending)
- 📋 Counter-wise token management

### Admin Features
- 🔄 Reset entire queue system
- 📊 View detailed statistics
- 📝 Access queue history/logs

## Project Structure

```
DS miniproject/
├── frontend/
│   ├── index.html          # Main HTML file
│   ├── styles.css          # CSS styling
│   └── script.js           # JavaScript frontend logic
└── backend/
    ├── app.py              # Flask application & API
    ├── requirements.txt    # Python dependencies
    └── bank_queue.db       # SQLite database (auto-created)
```

## Technologies Used

### Frontend
- **HTML5** - Structure and layout
- **CSS3** - Modern responsive styling with variables
- **JavaScript** - Dynamic interactivity and API communication

### Backend
- **Python 3.8+** - Server-side language
- **Flask** - Lightweight web framework
- **Flask-SQLAlchemy** - ORM for database operations
- **Flask-CORS** - Cross-origin resource sharing
- **SQLite** - Lightweight database

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser

### Step 1: Install Python Dependencies

Navigate to the backend folder and install required packages:

```bash
cd backend
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install Flask Flask-CORS Flask-SQLAlchemy SQLAlchemy
```

### Step 2: Start the Backend Server

Run the Flask application:

```bash
python app.py
```

You should see output like:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

The API will be available at `http://localhost:5000`

### Step 3: Open the Frontend

Open the `frontend/index.html` file in your web browser:

```bash
cd frontend
# On Windows:
start index.html

# On macOS:
open index.html

# On Linux:
firefox index.html
```

Or open it via a local web server for better functionality:

```bash
# Using Python built-in server (from frontend directory):
python -m http.server 8000

# Then visit: http://localhost:8000
```

## API Documentation

### Get All Tokens
```
GET /api/tokens
```
Returns all tokens in the system and current serving token.

**Response:**
```json
{
  "tokens": [
    {
      "id": 1,
      "token_number": 1,
      "customer_name": "John Doe",
      "service_type": "deposits",
      "status": "waiting",
      "counter_number": null,
      "created_at": "2025-11-11T10:30:00",
      "served_at": null
    }
  ],
  "current_serving": 1,
  "total": 5
}
```

### Create New Token
```
POST /api/tokens
Content-Type: application/json

{
  "customer_name": "John Doe",
  "service_type": "deposits"
}
```

**Service Types:**
- `deposits` - Deposit services
- `withdrawals` - Withdrawal services
- `loans` - Loan services
- `accounts` - New account opening

**Response:**
```json
{
  "token_number": 1,
  "formatted_token": "T-0001",
  "message": "Token created successfully"
}
```

### Cancel Token
```
DELETE /api/tokens/<token_number>
```

**Response:**
```json
{
  "message": "Token cancelled successfully"
}
```

### Call Next Token
```
POST /api/tokens/call-next
Content-Type: application/json

{
  "counter_number": "1"
}
```

**Response:**
```json
{
  "token_number": 1,
  "formatted_token": "T-0001",
  "counter_number": "1",
  "customer_name": "John Doe",
  "message": "Token called successfully"
}
```

### Skip Current Token
```
POST /api/tokens/skip
Content-Type: application/json

{
  "counter_number": "1"
}
```

**Response:**
```json
{
  "skipped_token": 1,
  "next_token": 2,
  "message": "Token skipped successfully"
}
```

### Get Statistics
```
GET /api/stats
```

**Response:**
```json
{
  "total_tokens": 10,
  "served": 5,
  "waiting": 3,
  "skipped": 2,
  "current_serving": 6,
  "average_wait_time": 9
}
```

### Get Queue Logs
```
GET /api/logs
```

**Response:**
```json
{
  "logs": [
    {
      "id": 1,
      "token_number": 1,
      "action": "served",
      "counter_number": "1",
      "timestamp": "2025-11-11T10:35:00"
    }
  ],
  "total": 5
}
```

### Health Check
```
GET /api/health
```

## Usage Guide

### For Customers

1. **Get a Token:**
   - Enter your name in the "Name" field
   - Select your service type from the dropdown
   - Click "Get Token"
   - Your token number will be displayed

2. **Monitor Queue Position:**
   - Your position updates automatically
   - Watch the "Current" section to see who's being served

3. **Cancel Token:**
   - Click "Cancel Token" if you need to leave
   - Your token will be removed from the queue

### For Staff

1. **Call Next Token:**
   - Select your counter number
   - Click "Call Next Token"
   - The next customer in line will be called

2. **Skip Token:**
   - Click "Skip Token" to move to the next customer
   - Useful if customer is unavailable

3. **View Statistics:**
   - See today's summary (served, skipped, pending counts)
   - Click "Refresh" to update manually

### For Administrators

- Use "Reset All" to clear the entire queue (daily reset)
- View queue logs for audit trail
- Access statistics endpoint for analysis

## Database Schema

### Tokens Table
```
- id: Integer (Primary Key)
- token_number: Integer (Unique)
- customer_name: String(100)
- service_type: String(50)
- status: String(20) [waiting, current, served, skipped]
- counter_number: String(10)
- created_at: DateTime
- served_at: DateTime
```

### Queue Logs Table
```
- id: Integer (Primary Key)
- token_number: Integer
- action: String(50) [created, served, skipped, cancelled, reset]
- counter_number: String(10)
- timestamp: DateTime
```

## Features Breakdown

### Real-Time Updates
- Queue automatically refreshes every 2 seconds
- No manual refresh needed for live updates
- Smooth animations and transitions

### Responsive Design
- Works on desktop, tablet, and mobile
- Adaptive grid layout
- Touch-friendly buttons and controls

### Error Handling
- User-friendly error messages
- Validation for all inputs
- Graceful degradation

### Data Persistence
- SQLite database stores all transactions
- Queue history maintained for auditing
- Daily statistics tracking

## Customization

### Modify Service Types
Edit the service types in `frontend/index.html`:

```html
<option value="deposits">Deposits</option>
<option value="withdrawals">Withdrawals</option>
<option value="loans">Loans</option>
<option value="accounts">New Accounts</option>
```

Add more counters by adding options to counter select:

```html
<option value="5">Counter 5</option>
```

### Change Colors
Edit CSS variables in `frontend/styles.css`:

```css
:root {
    --primary-color: #1e40af;
    --secondary-color: #0891b2;
    --success-color: #059669;
    /* ... more colors ... */
}
```

### Adjust Auto-Refresh Rate
In `frontend/script.js`, change the interval:

```javascript
setInterval(refreshQueue, 2000); // 2000 ms = 2 seconds
```

## Troubleshooting

### Backend Won't Start
- Check Python is installed: `python --version`
- Verify dependencies: `pip install -r requirements.txt`
- Ensure port 5000 is not in use

### Frontend Can't Connect to API
- Verify backend is running on `http://localhost:5000`
- Check browser console for CORS errors
- Ensure both frontend and backend are on same network

### Database Issues
- Delete `bank_queue.db` to reset database
- Check file permissions in the backend folder
- Run with admin privileges if on Windows

### Port Already in Use
To run on a different port, modify `app.py`:

```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)  # Changed to 5001
```

And update API_URL in `script.js`:

```javascript
const API_URL = 'http://localhost:5001/api';
```

## Performance Optimization

- SQLite is suitable for single-location deployments
- For multiple branches/locations, consider PostgreSQL
- Queue history is limited to 100 most recent entries
- Browser caching reduces API calls

## Security Considerations

For production deployment:
- Add authentication and authorization
- Validate all user inputs
- Use HTTPS instead of HTTP
- Implement rate limiting
- Add logging and monitoring
- Use environment variables for configuration
- Implement CSRF protection

## Future Enhancements

- SMS/Email notifications for customers
- Multilingual support
- Analytics dashboard
- Integration with core banking system
- Mobile app version
- Voice announcement system
- Multiple branch support
- User roles and permissions

## License

This project is open source and available for educational and commercial use.

## Support

For issues or questions, please refer to the documentation or check the browser console for error messages.

## Version History

### v1.0.0 (November 2025)
- Initial release
- Core queue management system
- Customer and staff interfaces
- Real-time updates
- SQLite database

---

**Created:** November 11, 2025
**Status:** Production Ready
