# Intelligent Hotel Reservation and Guest Services Portal

A production-grade, 5-layer architectural backend built with **FastAPI**, **SQLAlchemy**, and **Alembic** for an intelligent hotel reservation and guest services management platform.

---

## 5-Layer Backend Architecture

The backend strictly implements clean architecture with unidirectional dependency flow and strict layer boundary isolation:

```
Route (HTTP Transport)
   └── Controller (DTO Mapping & Coordination)
          └── Service (Business Rules, Hashing, Validation)
                 └── Repository (Queries & DB Transaction Management)
                        └── Model (SQLAlchemy ORM Entities)
```

### Architectural Guarantees & Constraints
1. **Model Isolation**: ONLY `app/repository/` imports from `app/model/`.
   - `route`, `controller`, and `service` layers never import any SQLAlchemy models.
   - All inter-layer data transfer is done exclusively via Pydantic schemas in `app/schema/`.
2. **Password Security**: Passwords are systematically hashed in the user service using salted PBKDF2-HMAC-SHA256 (`app/service/security.py`). The resulting `password_hash` is never exposed or returned in any API schema/response (`UserRead`).
3. **Append-Only Audit Logs**: The `audit_logs` entity is strictly immutable. It supports only `insert` (`POST /api/v1/audit-logs`), `get_by_id` (`GET /api/v1/audit-logs/{id}`), and real-time search & pagination (`GET /api/v1/audit-logs`). Update, delete, and delete-all endpoints and repository methods are completely omitted.
4. **Foreign Key Integrity Safeguards**: Both single deletion and bulk `delete_all` operations intercept MySQL `IntegrityError` (`ON DELETE RESTRICT`, error code 1451) and return clear, descriptive HTTP 409 Conflict responses (`FOREIGN_KEY_RESTRICTION`) instead of crashing with 500 Internal Server Errors.
5. **Real-Time Search & Pagination**: All collection endpoints support real-time querying via `?q=` along with `?page=` (default 1) and `?page_size=` (default 10), returning a consistent envelope:
   ```json
   {
     "items": [...],
     "total": 42,
     "page": 1,
     "total_pages": 5
   }
   ```

---

## API Endpoint Reference

All endpoints are prefixed with `/api/v1` and registered in `app/main.py`.

### 1. Users (`/api/v1/users`)
- `POST /api/v1/users` - Create user (hashes password in service layer).
- `GET /api/v1/users?page=1&page_size=10&q=` - Search & list users with pagination.
- `GET /api/v1/users/{user_id}` - Retrieve user by ID.
- `PUT /api/v1/users/{user_id}` - Update user attributes or password.
- `DELETE /api/v1/users/{user_id}` - Delete single user (returns 409 if referenced by guests/reservations).
- `DELETE /api/v1/users` - Bulk delete all users (FK protected).

### 2. Roles (`/api/v1/roles`)
- `POST /api/v1/roles` - Create role.
- `GET /api/v1/roles?page=1&page_size=10&q=` - Search & list roles with pagination.
- `GET /api/v1/roles/{role_id}` - Retrieve role by ID.
- `PUT /api/v1/roles/{role_id}` - Update role name or description.
- `DELETE /api/v1/roles/{role_id}` - Delete single role.
- `DELETE /api/v1/roles` - Bulk delete all roles.

### 3. Permissions (`/api/v1/permissions`)
- `POST /api/v1/permissions` - Create permission privilege code.
- `GET /api/v1/permissions?page=1&page_size=10&q=` - Search & list permissions with pagination.
- `GET /api/v1/permissions/{perm_id}` - Retrieve permission by ID.
- `PUT /api/v1/permissions/{perm_id}` - Update permission code or description.
- `DELETE /api/v1/permissions/{perm_id}` - Delete single permission.
- `DELETE /api/v1/permissions` - Bulk delete all permissions.

### 4. User Roles Association (`/api/v1/user-roles`)
- `POST /api/v1/user-roles` - Assign role to user (`user_id`, `role_id`).
- `GET /api/v1/user-roles?page=1&page_size=10&q=` - Search & list user role assignments.
- `GET /api/v1/user-roles/{user_id}/{role_id}` - Retrieve specific user role link.
- `PUT /api/v1/user-roles/{user_id}/{role_id}` - Update user role assignment.
- `DELETE /api/v1/user-roles/{user_id}/{role_id}` - Remove user role assignment.
- `DELETE /api/v1/user-roles` - Bulk remove all user role assignments.

### 5. Role Permissions Association (`/api/v1/role-permissions`)
- `POST /api/v1/role-permissions` - Assign permission to role (`role_id`, `permission_id`).
- `GET /api/v1/role-permissions?page=1&page_size=10&q=` - Search & list role permissions.
- `GET /api/v1/role-permissions/{role_id}/{permission_id}` - Retrieve specific role permission link.
- `PUT /api/v1/role-permissions/{role_id}/{permission_id}` - Update role permission assignment.
- `DELETE /api/v1/role-permissions/{role_id}/{permission_id}` - Remove role permission assignment.
- `DELETE /api/v1/role-permissions` - Bulk remove all role permission assignments.

### 6. Guests (`/api/v1/guests`)
- `POST /api/v1/guests` - Create guest profile linked 1:1 to user account.
- `GET /api/v1/guests?page=1&page_size=10&q=` - Search (name, phone, address) & list guests.
- `GET /api/v1/guests/{guest_id}` - Retrieve guest profile by ID.
- `PUT /api/v1/guests/{guest_id}` - Update guest contact and address details.
- `DELETE /api/v1/guests/{guest_id}` - Delete guest profile (returns 409 if active reservations exist).
- `DELETE /api/v1/guests` - Bulk delete all guests (FK protected).

### 7. Room Types (`/api/v1/room-types`)
- `POST /api/v1/room-types` - Create room category with capacity & nightly rate.
- `GET /api/v1/room-types?page=1&page_size=10&q=` - Search & list room types with pagination.
- `GET /api/v1/room-types/{rt_id}` - Retrieve room type by ID.
- `PUT /api/v1/room-types/{rt_id}` - Update room type name, rate, or capacity.
- `DELETE /api/v1/room-types/{rt_id}` - Delete room type (returns 409 if rooms exist).
- `DELETE /api/v1/room-types` - Bulk delete all room types (FK protected).

### 8. Rooms (`/api/v1/rooms`)
- `POST /api/v1/rooms` - Create room assigned to room type.
- `GET /api/v1/rooms?page=1&page_size=10&q=` - Search (room_number) & list rooms.
- `GET /api/v1/rooms/{room_id}` - Retrieve room by ID.
- `PUT /api/v1/rooms/{room_id}` - Update room details or service availability.
- `DELETE /api/v1/rooms/{room_id}` - Delete room (returns 409 if reservations exist).
- `DELETE /api/v1/rooms` - Bulk delete all rooms (FK protected).

### 9. Reservations (`/api/v1/reservations`)
- `POST /api/v1/reservations` - Create reservation with booking reference, guest, room, and date range.
- `GET /api/v1/reservations?page=1&page_size=10&q=` - Search (reference, status) & list reservations.
- `GET /api/v1/reservations/{res_id}` - Retrieve reservation by ID.
- `PUT /api/v1/reservations/{res_id}` - Update reservation dates or status.
- `DELETE /api/v1/reservations/{res_id}` - Delete reservation (returns 409 if service requests exist).
- `DELETE /api/v1/reservations` - Bulk delete all reservations (FK protected).

### 10. Service Categories (`/api/v1/service-categories`)
- `POST /api/v1/service-categories` - Create operational service category.
- `GET /api/v1/service-categories?page=1&page_size=10&q=` - Search & list service categories.
- `GET /api/v1/service-categories/{sc_id}` - Retrieve service category by ID.
- `PUT /api/v1/service-categories/{sc_id}` - Update service category name.
- `DELETE /api/v1/service-categories/{sc_id}` - Delete category (returns 409 if service requests exist).
- `DELETE /api/v1/service-categories` - Bulk delete all service categories (FK protected).

### 11. Service Requests (`/api/v1/service-requests`)
- `POST /api/v1/service-requests` - Create service request ticket linked to reservation.
- `GET /api/v1/service-requests?page=1&page_size=10&q=` - Search (description, status) & list tickets.
- `GET /api/v1/service-requests/{sr_id}` - Retrieve service request by ID.
- `PUT /api/v1/service-requests/{sr_id}` - Update ticket status, assignment, or description.
- `DELETE /api/v1/service-requests/{sr_id}` - Delete service request ticket.
- `DELETE /api/v1/service-requests` - Bulk delete all service requests.

### 12. Audit Logs (`/api/v1/audit-logs`) - Append-Only
- `POST /api/v1/audit-logs` - Record audit trail entry (user_id, action, entity, JSON diff).
- `GET /api/v1/audit-logs?page=1&page_size=10&q=` - Search (action, entity, IP) & list audit entries.
- `GET /api/v1/audit-logs/{log_id}` - Retrieve single audit entry by ID.
- *(Note: Update, Delete, and Delete-All are disabled by design for audit integrity.)*

---

## Running the Application

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive OpenAPI Documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
