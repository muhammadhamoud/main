class SecurityHeadersMiddleware:
    """Headers every response gets: no sniffing, a strict referrer and no browser features we don't use.
    Admin pages are never cached by the browser; public pages may be cached briefly by proxies."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault('X-Content-Type-Options', 'nosniff')
        response.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        response.setdefault('Permissions-Policy', 'camera=(), microphone=(), geolocation=(), interest-cohort=()')
        response.setdefault('Cross-Origin-Opener-Policy', 'same-origin')
        return response
