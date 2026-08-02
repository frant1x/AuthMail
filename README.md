# AuthMail

This application provides a fast user registration system with asynchronous email processing. When a user registers through the React frontend, the Django API creates the account and immediately hands off the email sending task to background Celery workers, ensuring instant UI responses and reliable background delivery.

## 🛠 Tech Stack

- **Backend:** Python, Django, Django REST Framework (DRF)
- **Frontend:** React, Bootstrap
- **Task Queue & Scheduling:** Celery, Celery Beat
- **Database & Cache:** PostgreSQL, Redis
- **Containerization:** Docker, Docker Compose

## 🏗️ Architecture: Transactional Outbox Pattern

To prevent data loss and ensure 100% reliable email delivery, this project implements the **Transactional Outbox Pattern**. This decouples business logic execution from external message dispatching.
![Project Architecture](./architecture.png)

### 🔄 Step-by-Step

1. **User Action:** The user fills in the form and clicks "Register" on the **React Frontend**.
2. **Atomic DB Transaction:** The **Django API** processes the request and executes a single database transaction in **PostgreSQL**:
   - Saves the new **User** record.
   - Creates an event in the **Outbox Table** with status `PENDING`.  
     _(If the transaction fails, neither record is saved, maintaining 100% data consistency)._
3. **Instant UI Response:** Django immediately responds to the frontend with `201 Created`. The React app shows a success screen **without making the user wait for the email to send**.
4. **Immediate Task Trigger (Hybrid Approach):** Upon transaction commit (`on_commit`), Django instantly dispatches the email task to the **Redis** queue for immediate execution.
5. **Periodic Fallback (Celery Beat):** **Celery Beat** runs periodically in the background to scan the Outbox table for any stuck or missed `PENDING` messages, pushing them back into Redis as a safety net.
6. **Worker Processing & Email Delivery:** The **Celery Worker** consumes tasks from Redis, sends the welcome email to the user's inbox, and marks the Outbox record status as `PROCESSED`.

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/frant1x/AuthMail.git
cd AuthMail
```

### 2. Build and run Docker containers

```bash
docker compose up --build
```

### 3. 🌐 Services Access

Once the containers are running, you can access the main endpoints:

- 🎨 **Frontend UI:** http://localhost:5173 — Open in your browser to interact with the registration form.
- 📩 **Registration API:** `POST http://localhost:8000/api/auth/register/` — Backend endpoint that accepts POST requests to create new user accounts.
