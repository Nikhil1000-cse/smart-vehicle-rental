from functools import wraps
from django.shortcuts import redirect

from .tab_auth import (
    create_tab_session,
    require_tab_session,
)


def admin_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        tab_session, sid = require_tab_session(request)

        # -----------------------------------------
        # No tab session
        # -----------------------------------------
        if not tab_session:

            if not sid:
                sid = create_tab_session()

            return redirect(
                f"/login/?sid={sid}"
            )

        # -----------------------------------------
        # Check role
        # -----------------------------------------
        if tab_session.get("role") != "admin":

            return redirect(
                f"/?sid={sid}"
            )

        # -----------------------------------------
        # Admin authenticated
        # -----------------------------------------
        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapper


def customer_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        tab_session, sid = require_tab_session(request)

        # -----------------------------------------
        # No SID
        # -----------------------------------------
        if not sid:

            sid = create_tab_session()

            return redirect(
                f"/login/?sid={sid}"
            )

        # -----------------------------------------
        # SID exists but session doesn't
        # -----------------------------------------
        if not tab_session:

            return redirect(
                f"/login/?sid={sid}"
            )

        # -----------------------------------------
        # Wrong role
        # -----------------------------------------
        if tab_session.get("role") != "customer":

            return redirect(
                f"/?sid={sid}"
            )

        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapper



def owner_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        tab_session, sid = require_tab_session(request)

        # -----------------------------------------
        # No SID
        # -----------------------------------------
        if not sid:

            sid = create_tab_session()

            return redirect(
                f"/login/?sid={sid}"
            )

        # -----------------------------------------
        # SID exists but no session
        # -----------------------------------------
        if not tab_session:

            return redirect(
                f"/login/?sid={sid}"
            )

        # -----------------------------------------
        # Wrong role
        # -----------------------------------------
        if tab_session.get("role") != "owner":

            return redirect(
                f"/?sid={sid}"
            )

        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapper