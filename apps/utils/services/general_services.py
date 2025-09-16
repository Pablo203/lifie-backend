from django.contrib.auth.models import User
from uuid import UUID

def get_user_by_id(user_id: int) -> User:
    """
    Fetch a user by their ID. Raises User.DoesNotExist if the user is not found.
    """
    if (user_id == ''):
        return None
    return User.objects.get(id=user_id)

def get_bool_from_string(value: str) -> bool:
    if (value == 'true'):
        return True
    if (value == 'false'):
        return False
    return value

def is_valid_uuid(val):
    try:
        return str(UUID(str(val))) == str(val)
    except ValueError:
        return False