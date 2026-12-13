users = {
    "C001": "Customer",
    "C002": "Customer",
    "C003": "Customer",
    "S001": "Staff",
    "S002": "Staff",
    "M001": "Manager"
}

permissions = {
    "Customer": {
        "view_rides"
    },
    "Staff": {
        "view_rides",
        "update_ride"
    },
    "Manager": {
        "create_ride",
        "view_rides",
        "update_ride",
        "view_security_reports"
    }
}

def has_permission(user_id, permission):
    role = users.get(user_id)
    if role is None:
        return False
    return permission in permissions.get(role, set())
