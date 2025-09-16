from django.http import JsonResponse
from django.contrib.auth.models import User

class CatchUserDoesNotExistMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.excluded_paths = [
            '/api/token/',
            '/api/register/',
            '/api/check-username/'
            '/api/verify-email/<uidb64>/<token>/',
            '/api/password-reset/',
            '/api/password-reset-confirm/<str:token>/',
            '/api/user-2fa/',
            '/api/topt/',

            '/api/subscriptions/checkout-session/',
            '/api/subscriptions/cancel-subscription/',

            '/api/finances/categories/<int:category_id>/',
            '/api/finances/categories/',

            '/api/finances/incomes/change-account/',
            '/api/finances/incomes/change-accounts-on-delete/',
            '/api/finances/incomes/change-category/',
            '/api/finances/incomes/change-categories-on-delete/',
            '/api/finances/incomes/<int:income_id>/',
            '/api/finances/incomes/',

            '/api/finances/expenses/change-account/',
            '/api/finances/expenses/change-accounts-on-delete/',
            '/api/finances/expenses/change-category/',
            '/api/finances/expenses/change-categories-on-delete/',
            '/api/finances/expenses/<int:expense_id>/',
            '/api/finances/expenses/',

            '/api/finances/accounts/<int:account_id>/',
            '/api/finances/accounts/',

            '/api/finances/budgets/<int:budget_id>/',
            '/api/finances/budgets/',

            '/api/finances/dropdowns/categories/',
            '/api/finances/dropdowns/accounts/',
            '/api/finances/dropdowns/colors/'
        ]

    def __call__(self, request):
        if request.path in self.excluded_paths:
            return self.get_response(request)

        try:
            response = self.get_response(request)
        except User.DoesNotExist as e:
            return JsonResponse(
                {"details": str(e), "detail": "User does not exist"},
                status=404,
            )

        return response
