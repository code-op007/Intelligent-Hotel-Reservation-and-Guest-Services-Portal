from app.route.audit_log import router as audit_log_router
from app.route.guest import router as guest_router
from app.route.permission import router as permission_router
from app.route.reservation import router as reservation_router
from app.route.role import router as role_router
from app.route.role_permissions import router as role_permission_router
from app.route.room import router as room_router
from app.route.room_type import router as room_type_router
from app.route.service_category import router as service_category_router
from app.route.service_request import router as service_request_router
from app.route.user import router as user_router
from app.route.user_roles import router as user_role_router

all_routers = [
    user_router,
    role_router,
    permission_router,
    user_role_router,
    role_permission_router,
    guest_router,
    room_type_router,
    room_router,
    reservation_router,
    service_category_router,
    service_request_router,
    audit_log_router,
]

__all__ = [
    "user_router",
    "role_router",
    "permission_router",
    "user_role_router",
    "role_permission_router",
    "guest_router",
    "room_type_router",
    "room_router",
    "reservation_router",
    "service_category_router",
    "service_request_router",
    "audit_log_router",
    "all_routers",
]
