from .tab_auth import get_tab_session


def tab_session_context(request):
    """
    Provides the current browser-tab session to every template.

    The project uses:
        ?sid=<tab-session-id>

    for authentication.

    Do NOT use request.session.role for application roles.
    """

    # Get SID from GET first, then POST.
    sid = request.GET.get("sid")

    if not sid:
        sid = request.POST.get("sid")

    tab_session = None

    if sid:
        tab_session = get_tab_session(sid)

    role = None

    if tab_session:
        role = tab_session.get("role")

    return {
        # Main variable used by templates
        "sid": sid,

        # Backward-compatible variable
        "tab_sid": sid,

        # Complete tab session
        "tab_session": tab_session,

        # Current role
        "user_role": role,
    }