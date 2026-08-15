from .api import get_current_user


def get_logged_in_user(request):
    """
    Returns:
        token, user

    token -> JWT token
    user -> current logged in user dict
    """

    token = request.session.get("access_token")

    if not token:
        return None, None

    result = get_current_user(token)

    if not result.get("success"):
        return None, None

    return token, result["data"]