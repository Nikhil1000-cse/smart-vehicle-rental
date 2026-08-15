from django.utils.deprecation import MiddlewareMixin


class MultiSessionMiddleware(MiddlewareMixin):

    def process_request(self, request):

        session_name = request.GET.get("session")

        if session_name:

            request.session_cookie_name = f"sessionid_{session_name}"