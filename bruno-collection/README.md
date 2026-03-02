# Mealio API - Bruno Collection

This is a complete Bruno API collection for the Mealio Backend API.

## 📦 What's Included

This collection contains all API endpoints organized into the following folders:

### 1. **Auth** (7 endpoints)
- Register - Create a new user account
- Login - Authenticate and get access tokens
- Verify Email - Verify user email address
- Refresh Token - Get new access token using refresh token
- Forgot Password - Request password reset
- Reset Password - Reset password with token
- Resend Verification - Resend email verification

### 2. **Mess** (10 endpoints)
- Create Mess - Create a new mess
- Get Mess Details - Get detailed information about a mess
- Update Mess - Update mess information
- Join Mess - Join a mess using invite code
- Get Members - List all members of a mess
- Add Member - Add a new member to the mess
- Update Member - Update member role and status
- Remove Member - Remove a member from the mess
- Leave Mess - Leave a mess
- List All Messes - Get all messes for the current user

### 3. **Meals** (7 endpoints)
- Create Meal Attendance - Mark attendance for a meal
- Get Meal Attendance - Get meal attendance records
- Update Meal Attendance - Update meal attendance
- Delete Meal Attendance - Delete meal attendance record
- Get Daily Summary - Get daily meal summary
- Get User Summary - Get user-wise meal summary
- Get Meal Rate - Calculate meal rate for a period

### 4. **Expenses** (7 endpoints)
- Create Expense - Add a new expense
- Get Expenses - List expenses with filters
- Get Expense by ID - Get single expense details
- Update Expense - Update an expense
- Delete Expense - Delete an expense
- Get Expense Summary - Get expense summary by category and user
- Get User Balance - Calculate user balance based on expenses and meals

### 5. **Duties** (7 endpoints)
- Create Duty - Assign a duty to a member
- Get Duties - List duties with filters
- Get Upcoming Duties - Get upcoming duties for a mess
- Get My Duties - Get current user's duties
- Update Duty - Update duty details or status
- Delete Duty - Delete a duty assignment
- Rotate Duties - Auto-rotate duties for a period

## 🚀 Getting Started

### 1. Install Bruno
Download and install Bruno from [https://www.usebruno.com/](https://www.usebruno.com/)

### 2. Open Collection
1. Launch Bruno
2. Click "Open Collection"
3. Navigate to `mealio-backend/bruno-collection`
4. Select the folder

### 3. Configure Environment
1. Select "Local" environment from the dropdown
2. Update the environment variables if needed:
   - `base_url`: Your API base URL (default: http://localhost:8000)
   - `api_prefix`: API version prefix (default: /api/v1)
   - `access_token`: Will be auto-filled after login
   - `refresh_token`: Will be auto-filled after login

### 4. Start Testing
1. First, run **Auth > Register** to create a new account
2. Then run **Auth > Login** - this will automatically save the tokens
3. Now you can test any authenticated endpoint!

## 🔐 Authentication

Most endpoints require authentication. After a successful login, the access token is automatically saved to the environment variable and will be used in subsequent requests.

The collection uses Bearer token authentication:
```
Authorization: Bearer {{access_token}}
```

## 📝 Usage Tips

### Automatic Token Management
The Login and Refresh Token endpoints have post-response scripts that automatically save the tokens to environment variables. You don't need to copy-paste tokens manually!

### Path Parameters
Endpoints with path parameters (like `:mess_id`, `:user_id`) have default values set. Update them in the "Params" tab before sending the request.

### Query Parameters
Query parameters are pre-configured with example values. Modify them in the "Params" tab as needed.

### Request Bodies
All POST and PUT requests have example JSON bodies. Update the values according to your needs.

## 🔄 Typical Workflow

### Setting up a Mess
1. Register and Login
2. Create a Mess
3. Add Members or share the invite code
4. Members can join using the invite code

### Managing Meals
1. Create Meal Attendance for your meals
2. View Daily Summary to see total meals
3. Check Meal Rate to calculate cost per meal

### Tracking Expenses
1. Add Expenses as they occur
2. View Expense Summary to see breakdown
3. Check User Balance to see who owes what

### Duty Rotation
1. Create individual duties or use Rotate Duties for automatic assignment
2. Check Upcoming Duties to see who's next
3. Update duty status when completed

## 🌍 Environments

The collection comes with a "Local" environment pre-configured. You can create additional environments for:
- Development
- Staging
- Production

Just duplicate the Local environment and update the `base_url` accordingly.

## 📊 Data Models

### Meal Types
- `breakfast`
- `lunch`
- `dinner`

### Expense Categories
- `groceries`
- `utilities`
- `maintenance`
- `other`

### Duty Types
- `cooking`
- `cleaning`
- `shopping`
- `other`

### Duty Status
- `pending`
- `completed`
- `cancelled`

## ⚙️ Backend Setup

Make sure your Mealio backend is running before testing the APIs:

```bash
cd mealio-backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## 📖 API Documentation

For detailed API documentation, visit the interactive docs when the server is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🤝 Contributing

If you find any issues or want to add more examples, feel free to update the collection!

---

Happy Testing! 🎉
