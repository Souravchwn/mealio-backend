# Mealio API Collection Info

## Collection Statistics

- **Total Endpoints**: 38
- **Collections**: 5 (Auth, Mess, Meals, Expenses, Duties)
- **Environment**: 1 (Local)

## Quick Reference

### Authentication Endpoints (7)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login and get tokens |
| POST | `/api/v1/auth/verify-email` | Verify email address |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| POST | `/api/v1/auth/forgot-password` | Request password reset |
| POST | `/api/v1/auth/reset-password` | Reset password |
| POST | `/api/v1/auth/resend-verification` | Resend verification email |

### Mess Management Endpoints (10)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/mess` | Create new mess |
| GET | `/api/v1/mess` | List all messes |
| GET | `/api/v1/mess/{mess_id}` | Get mess details |
| PUT | `/api/v1/mess/{mess_id}` | Update mess |
| POST | `/api/v1/mess/{mess_id}/join` | Join mess with invite code |
| POST | `/api/v1/mess/{mess_id}/leave` | Leave mess |
| GET | `/api/v1/mess/{mess_id}/members` | Get mess members |
| POST | `/api/v1/mess/{mess_id}/members` | Add member to mess |
| PUT | `/api/v1/mess/{mess_id}/members/{user_id}` | Update member role |
| DELETE | `/api/v1/mess/{mess_id}/members/{user_id}` | Remove member |

### Meal Attendance Endpoints (7)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/meals/attendance` | Create meal attendance |
| GET | `/api/v1/meals/attendance` | Get meal attendance records |
| PUT | `/api/v1/meals/attendance/{attendance_id}` | Update meal attendance |
| DELETE | `/api/v1/meals/attendance/{attendance_id}` | Delete meal attendance |
| GET | `/api/v1/meals/summary/daily` | Get daily meal summary |
| GET | `/api/v1/meals/summary/user` | Get user meal summary |
| GET | `/api/v1/meals/rate` | Calculate meal rate |

### Expense Management Endpoints (7)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/expenses` | Create expense |
| GET | `/api/v1/expenses` | List expenses |
| GET | `/api/v1/expenses/{expense_id}` | Get expense by ID |
| PUT | `/api/v1/expenses/{expense_id}` | Update expense |
| DELETE | `/api/v1/expenses/{expense_id}` | Delete expense |
| GET | `/api/v1/expenses/summary/{mess_id}` | Get expense summary |
| GET | `/api/v1/expenses/balance/{mess_id}` | Get user balance |

### Duty Rotation Endpoints (7)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/duties` | Create duty assignment |
| GET | `/api/v1/duties` | List duties |
| GET | `/api/v1/duties/upcoming/{mess_id}` | Get upcoming duties |
| GET | `/api/v1/duties/my-duties` | Get my duties |
| PUT | `/api/v1/duties/{duty_id}` | Update duty |
| DELETE | `/api/v1/duties/{duty_id}` | Delete duty |
| POST | `/api/v1/duties/rotate` | Auto-rotate duties |

## Environment Variables

```
base_url: http://localhost:8000
api_prefix: /api/v1
access_token: (auto-filled after login)
refresh_token: (auto-filled after login)
```

## Testing Flow

1. **Setup Phase**
   - Register → Login → Create Mess

2. **Member Management**
   - Add Members or Share Invite Code → Join Mess

3. **Daily Operations**
   - Mark Meal Attendance → Add Expenses → Assign Duties

4. **Reports & Analytics**
   - Check Daily Summary → View Expense Summary → Calculate Meal Rate → Check User Balance

## Notes

- All endpoints except Auth require Bearer token authentication
- Tokens are automatically managed by post-response scripts
- Date format: `YYYY-MM-DD` (e.g., 2024-01-15)
- DateTime format: `YYYY-MM-DDTHH:mm:ss` (e.g., 2024-01-15T10:00:00)
