# Cloud Workspace Manager Backend

Production-style Flask REST API for the Cloud Workspace Manager frontend.

## Stack

- Python Flask
- MongoDB Atlas with PyMongo
- JWT authentication
- bcrypt password hashing
- Flask-CORS
- python-dotenv
- Local file uploads with an Azure-ready upload utility boundary

## Setup

1. Create a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env`.
4. Add your MongoDB Atlas connection string to `.env`.
5. Run the backend:

```bash
python app.py
```

## Environment Variables

```env
FLASK_ENV=development
FLASK_DEBUG=True
PORT=5000
MONGO_URI=mongodb+srv://...
MONGO_DB_NAME=cloud_workspace_manager
JWT_SECRET_KEY=replace-with-a-long-random-secret
JWT_EXPIRES_IN_HOURS=24
FRONTEND_URL=*
```

## API Routes

### Health

```text
GET /
GET /api/health
```

### Auth

```text
POST /api/auth/register
POST /api/auth/login
```

Register body:

```json
{
  "name": "Alex Morgan",
  "email": "alex@example.com",
  "password": "Password123"
}
```

Login body:

```json
{
  "email": "alex@example.com",
  "password": "Password123"
}
```

Both successful auth routes return a JWT:

```json
{
  "token": "Bearer token here",
  "user": {}
}
```

### Protected Requests

Use this header for all private routes:

```text
Authorization: Bearer <token>
```

JWT works by signing the logged-in user's id with `JWT_SECRET_KEY`. The API checks that signature on protected routes, rejects expired or invalid tokens, and loads the current user into Flask's `g.current_user`.

### Tasks

```text
GET /api/tasks?search=roadmap&status=Pending&priority=High
POST /api/tasks
PUT /api/tasks/<id>
DELETE /api/tasks/<id>
```

Task body:

```json
{
  "title": "Prepare analytics brief",
  "description": "Summarize workspace activity",
  "priority": "High",
  "status": "Pending",
  "dueDate": "2026-06-12"
}
```

### Notes

```text
GET /api/notes?search=meeting
POST /api/notes
PUT /api/notes/<id>
DELETE /api/notes/<id>
```

Note body:

```json
{
  "title": "Meeting recap",
  "content": "Team agreed on next sprint priorities."
}
```

### Profile

```text
GET /api/profile
PUT /api/profile
```

Profile update body:

```json
{
  "name": "Alex Morgan",
  "email": "alex@example.com"
}
```

Password change body:

```json
{
  "currentPassword": "Password123",
  "newPassword": "NewPassword123"
}
```

### Files

```text
POST /api/files/upload
GET /api/files
DELETE /api/files/<id>
```

Use Postman form-data for upload:

```text
key: files
type: File
```

### Dashboard

```text
GET /api/dashboard
```

Returns counts and recent tasks, notes, and files for the logged-in user.

## Deployment Notes

- Set real environment variables on Render or Azure.
- Do not deploy `.env`.
- Use a strong `JWT_SECRET_KEY`.
- Restrict `FRONTEND_URL` to the deployed frontend origin in production.
- Replace local `utils/upload.py` storage with Azure Blob Storage when ready; route code can stay the same if the utility keeps returning the same metadata shape.
