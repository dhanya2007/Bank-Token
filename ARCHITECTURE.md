# Bank Token Queue System - System Architecture

## 📊 System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    BANK QUEUE SYSTEM                        │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                       WEB BROWSER                               │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                    FRONTEND (HTML/CSS/JS)                  │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │ │
│  │  │  Customer    │  │Queue Display │  │  Staff       │      │ │
│  │  │  Section     │  │ & Statistics │  │  Controls    │      │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │ │
│  │                      ↓ ↑ (API Calls)                        │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
              │
              │ HTTP/REST API
              │
┌─────────────────────────────────────────────────────────────────┐
│              BACKEND (Flask Python Server)                       │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                  API Endpoints                            │  │
│  │  • GET /api/tokens                                        │  │
│  │  • POST /api/tokens (Create)                              │  │
│  │  • DELETE /api/tokens/:id                                 │  │
│  │  • POST /api/tokens/call-next                             │  │
│  │  • POST /api/tokens/skip                                  │  │
│  │  • GET /api/stats                                         │  │
│  └───────────────────────────────────────────────────────────┘  │
│                      ↓ ↑ (CRUD Operations)                      │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              Database Models                              │  │
│  │  • Token (token_number, customer_name, service, status)   │  │
│  │  • QueueLog (token_number, action, timestamp)             │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
              │
              │ SQLAlchemy ORM
              │
┌─────────────────────────────────────────────────────────────────┐
│                SQLite Database                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  bank_queue.db                                          │   │
│  │  ├── tokens (table)                                     │   │
│  │  └── queue_logs (table)                                 │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow Diagram

### Customer Getting a Token

```
Customer
   │
   ├─ Enter Name & Service Type
   │
   └─→ [Get Token Button]
        │
        └─→ POST /api/tokens {name, service}
             │
             └─→ Backend Processing
                  │
                  ├─ Generate Token Number
                  ├─ Create Token Record (DB)
                  ├─ Log Action
                  │
                  └─→ Return Token JSON
                       │
                       └─→ Frontend Display
                            │
                            ├─ Show Token: T-0001
                            ├─ Update Position
                            └─ Disable Form
```

### Staff Calling Next Token

```
Staff Member
   │
   ├─ Select Counter Number
   │
   └─→ [Call Next Token]
        │
        └─→ POST /api/tokens/call-next {counter}
             │
             └─→ Backend Processing
                  │
                  ├─ Get First Waiting Token
                  ├─ Mark Previous as Served
                  ├─ Update Status to Current
                  ├─ Log Action
                  │
                  └─→ Return Token Details
                       │
                       └─→ Frontend Updates
                            │
                            ├─ Current Section: T-0001
                            ├─ Queue List Updates
                            └─ Customer Position Updates
```

## 👥 User Roles

```
┌─────────────────────────────────────────────┐
│             USER ROLES                      │
├─────────────────────────────────────────────┤
│                                             │
│  👤 CUSTOMER                                │
│  ├─ Get Token                               │
│  ├─ View Position                           │
│  ├─ Cancel Token                            │
│  └─ View Queue Status                       │
│                                             │
│  👨‍💼 STAFF                                    │
│  ├─ Call Next Token                         │
│  ├─ Skip Token                              │
│  ├─ View Daily Statistics                   │
│  ├─ Select Counter                          │
│  └─ Refresh Queue                           │
│                                             │
│  👨‍💻 ADMIN                                    │
│  ├─ All Staff Functions                     │
│  ├─ Reset All Tokens                        │
│  ├─ View Logs                               │
│  └─ System Statistics                       │
│                                             │
└─────────────────────────────────────────────┘
```

## 📱 Frontend Components

```
┌─────────────────────────────────────────────────────────────┐
│                    INTERFACE LAYOUT                         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────┐   │
│  │           HEADER (Branding)                        │   │
│  │     Bank Token Queue System                        │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────┐  ┌────────────────┐  ┌──────────────┐   │
│  │  CUSTOMER    │  │  QUEUE DISPLAY │  │    STAFF     │   │
│  │  PANEL       │  │                │  │    PANEL     │   │
│  │              │  │  Current: T001 │  │              │   │
│  │ [Get Token]  │  │  Total: 5      │  │ [Call Next]  │   │
│  │ [Cancel]     │  │  Wait: ~15 min │  │ [Skip]       │   │
│  │              │  │                │  │ [Reset]      │   │
│  │              │  │ Queue List:    │  │              │   │
│  │              │  │ T-0001 (John)  │  │ Stats:       │   │
│  │              │  │ T-0002 (Jane)  │  │ Served: 10   │   │
│  │              │  │ T-0003 (Bob)   │  │ Skipped: 2   │   │
│  └──────────────┘  └────────────────┘  └──────────────┘   │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │               FOOTER                                │   │
│  │  © 2025 Bank Token Queue System                    │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 🗄️ Database Schema

### Tokens Table
```
┌─────────────────────────────────────────┐
│         TOKENS TABLE                    │
├─────────────────────────────────────────┤
│ id (PK)          : Integer              │
│ token_number     : Integer (Unique)     │
│ customer_name    : String(100)          │
│ service_type     : String(50)           │
│   - deposits                            │
│   - withdrawals                         │
│   - loans                               │
│   - accounts                            │
│ status           : String(20)           │
│   - waiting                             │
│   - current                             │
│   - served                              │
│   - skipped                             │
│ counter_number   : String(10)           │
│ created_at       : DateTime             │
│ served_at        : DateTime             │
└─────────────────────────────────────────┘
```

### Queue Logs Table
```
┌─────────────────────────────────────────┐
│      QUEUE_LOGS TABLE                   │
├─────────────────────────────────────────┤
│ id (PK)          : Integer              │
│ token_number     : Integer              │
│ action           : String(50)           │
│   - created                             │
│   - served                              │
│   - skipped                             │
│   - cancelled                           │
│   - reset                               │
│ counter_number   : String(10)           │
│ timestamp        : DateTime             │
└─────────────────────────────────────────┘
```

## 🔌 API Response Flow

### GET /api/tokens Response
```json
{
  "tokens": [
    {
      "id": 1,
      "token_number": 1,
      "customer_name": "John Doe",
      "service_type": "deposits",
      "status": "current",
      "counter_number": "1",
      "created_at": "2025-11-11T10:30:00",
      "served_at": null
    }
  ],
  "current_serving": 1,
  "total": 5
}
```

## ⚙️ Service Types

```
Service Type    Description         Typical Duration
────────────────────────────────────────────────
deposits        Money Deposits      2-3 minutes
withdrawals     Cash Withdrawals    2-3 minutes
loans           Loan Inquiries      5-10 minutes
accounts        New Account Open    10-15 minutes
```

## 🎯 Token Status Flow

```
              START
                │
                ▼
        ┌──────────────┐
        │   WAITING    │ ◄─── Customer gets token here
        └──────┬───────┘
               │
        ┌──────┴──────────┐
        │                 │
    [Skip]           [Call Next]
        │                 │
        ▼                 ▼
    ┌────────┐      ┌─────────────┐
    │ SKIPPED│      │   CURRENT   │ ◄─── Being served at counter
    └────────┘      └─────┬───────┘
                          │
                     [Service Done]
                          │
                          ▼
                      ┌────────┐
                      │ SERVED │ ◄─── Completed
                      └────────┘
                          │
                        END
```

## 📊 Statistics Calculation

```
Total Tokens = Count(all tokens)
Served Count = Count(status = 'served')
Skipped Count = Count(status = 'skipped')
Waiting Count = Count(status = 'waiting')
Current Token = Token(status = 'current')

Average Wait Time = Waiting Count × 3 minutes
                   (assumes 3 min per customer)
```

## 🔐 Security Layers

```
┌─────────────────────────────┐
│    INPUT VALIDATION         │
├─────────────────────────────┤
│ • Required fields check     │
│ • Type validation           │
│ • Length limits             │
└─────────────────────────────┘
           ↓
┌─────────────────────────────┐
│    API ENDPOINTS            │
├─────────────────────────────┤
│ • CORS enabled              │
│ • Error handling            │
│ • Exception logging         │
└─────────────────────────────┘
           ↓
┌─────────────────────────────┐
│    DATABASE LAYER           │
├─────────────────────────────┤
│ • ORM (SQLAlchemy)          │
│ • Transaction rollback      │
│ • SQL injection prevention  │
└─────────────────────────────┘
```

## 🚀 Deployment Architecture

```
For Production:
┌──────────────────────────────────────┐
│  Load Balancer (nginx/Apache)        │
├──────────────────────────────────────┤
│  Flask Application Servers           │
│  (Gunicorn/uWSGI)                    │
├──────────────────────────────────────┤
│  PostgreSQL Database                 │
│  (For scalability)                   │
├──────────────────────────────────────┤
│  Redis Cache                         │
│  (For performance)                   │
└──────────────────────────────────────┘
```

---

For more details, refer to README.md and QUICKSTART.md
