import uuid

from django.core.cache import cache


TAB_SESSION_TIMEOUT = 60 * 60 * 24


def create_tab_session():

    return uuid.uuid4().hex


def save_tab_session(
    sid,
    token,
    user,
):
    cache.set(
        f"tab_session:{sid}",
        {
            "access_token": token,
            "token_type": "bearer",

            "user_id": str(user["id"]),

            "full_name": user.get(
                "full_name",
                ""
            ),

            "email": user.get(
                "email",
                ""
            ),

            "role": str(
                user["role"]
            ).strip().lower(),

            # Each browser tab gets its own city
            "city": None,
        },

        timeout=TAB_SESSION_TIMEOUT,
    )


def get_tab_session(sid):

    if not sid:
        return None

    return cache.get(
        f"tab_session:{sid}"
    )


def delete_tab_session(sid):

    if sid:
        cache.delete(
            f"tab_session:{sid}"
        )


def require_tab_session(request):

    sid = (
        request.GET.get("sid")
        or request.POST.get("sid")
    )

    if not sid:
        return None, None

    session = get_tab_session(
        sid
    )

    if not session:
        return None, sid

    return session, sid


def update_tab_city(sid, city):

    if not sid:
        return False

    session = get_tab_session(sid)

    if not session:
        return False

    session["city"] = city

    cache.set(
        f"tab_session:{sid}",
        session,
        timeout=TAB_SESSION_TIMEOUT,
    )

    return True