from .settings import *

# Most application tests use Django's client.login() helper, which calls
# authenticate(request=None). Axes deliberately requires a real request.
# Disable it for the broad unit/integration suite and re-enable it explicitly
# in accounts.tests_login_security for real login-view lockout tests.
AXES_ENABLED = False
