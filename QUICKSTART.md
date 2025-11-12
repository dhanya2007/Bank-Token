# Quick Start Guide

## For Windows Users

### 1. Install Python Dependencies (First Time Only)

Open PowerShell in the `backend` folder and run:

```powershell
pip install -r requirements.txt
```

### 2. Start the Backend Server

In the `backend` folder:

```powershell
python app.py
```

Keep this terminal open. You should see:
```
 * Running on http://127.0.0.1:5000
```

### 3. Open the Frontend

In a new PowerShell terminal, navigate to the `frontend` folder:

```powershell
python -m http.server 8000
```

Then open your browser and go to:
```
http://localhost:8000
```

---

## For macOS/Linux Users

### 1. Install Python Dependencies

```bash
cd backend
pip3 install -r requirements.txt
```

### 2. Start Backend

```bash
python3 app.py
```

### 3. Open Frontend

In another terminal:

```bash
cd frontend
python3 -m http.server 8000
```

Visit: `http://localhost:8000`

---

## Testing the System

### Customer Workflow
1. Enter a name (e.g., "John Doe")
2. Select a service type (Deposits, Withdrawals, Loans, Accounts)
3. Click "Get Token"
4. Your token number appears (T-0001, T-0002, etc.)
5. Watch your position update in the queue

### Staff Workflow
1. Select a counter number (1-4)
2. Click "Call Next Token" to serve a customer
3. Click "Skip Token" to skip current customer
4. View statistics in the summary section

### Admin Workflow
1. Click "Refresh" to manually update queue
2. Click "Reset All" to clear the entire queue (use carefully!)

---

## What Each Section Does

### Customer Section (Left)
- Get new tokens
- View your token number
- See your position in queue
- Cancel your token if needed

### Queue Status (Center)
- Shows currently serving token
- Total customers in queue
- Average wait time
- List of all tokens in order

### Staff Section (Right)
- Counter selection
- Call next customer
- Skip customer
- Today's statistics
- Reset queue

---

## Common Scenarios

### Scenario 1: Morning Opening
1. Admin clicks "Reset All" to clear previous day's queue
2. System is ready for new customers

### Scenario 2: Customer Arrives
1. Customer enters name and selects service
2. Gets token (e.g., T-0001)
3. Sees position "1" in queue

### Scenario 3: Staff Serving Customer
1. Staff member selects counter
2. Clicks "Call Next Token"
3. T-0001 moves to "Now Serving" status
4. Next token automatically becomes T-0002

### Scenario 4: Customer Leaves
1. Customer clicks "Cancel Token"
2. Token is removed from queue
3. Staff auto-calls next token

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Backend won't start | Ensure Python is installed: `python --version` |
| Port 5000 in use | Close other applications or change port in app.py |
| Frontend can't connect | Verify backend is running, check http://localhost:5000 |
| Token not showing | Refresh the page or click "Refresh" button |
| Database error | Delete `backend/bank_queue.db` and restart |

---

## Keyboard Shortcuts (Optional Enhancement)

Currently all functions are button-based. Future versions could add:
- `Ctrl + T` = Get Token
- `Ctrl + N` = Call Next
- `Ctrl + S` = Skip Token
- `Ctrl + R` = Reset Queue

---

## Tips & Tricks

✅ **Best Practices:**
- Open frontend in one browser window
- Open staff panel in another for easy switching
- Monitor stats to optimize counter efficiency

⏱️ **Optimization:**
- Assign specific service types to specific counters
- Call next token during customer service completion
- Review daily statistics to identify bottlenecks

📊 **Monitoring:**
- Check "Average Wait" to see queue pressure
- Track "Served" count for efficiency metrics
- Identify peak hours from logs

---

## Next Steps

1. ✅ Backend running on port 5000
2. ✅ Frontend running on port 8000
3. ✅ Try getting a token as a customer
4. ✅ Try calling tokens as staff
5. 🚀 Ready for production deployment!

---

## Getting Help

- Check browser console (F12) for error messages
- Verify both servers are running
- Check README.md for detailed documentation
- Look at API responses in Network tab

Enjoy your Bank Token Queue System! 🎉
