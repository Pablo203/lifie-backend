from django.urls import path
from .views.category_views import FinanceCategoryView, FinanceCategoryGet
from .views.account_views import FinanceAccountView, FinanceAccountGet, FinanceAccountPut
from .views.expense_views import FinanceExpenseView, FinanceExpenseGet, FinanceExpensePut
from .views.income_views import FinanceIncomeView, FinanceIncomeGet, FinanceIncomePut
from .views.summaries_views import FinanceSummariesGet
from .views.credit_views import FinanceCreditView, FinanceCreditGet, FinanceCreditPut
    
from .views.budget_views import FinanceBudgetView, FinanceBudgetGet

from .views.reccuring_expense_views import FinanceReccuringExpenseView, FinanceReccuringExpenseGet

from .views.user_preferences_views import FinanceUserPreferencesView



urlpatterns = [
    path('user-preferences/', FinanceUserPreferencesView.as_view(), name='user_finance_preferences_view'),
    path('categories/by-id/<str:category_id>/', FinanceCategoryGet.get_user_category_by_id, name='get_category'),
    path('categories/by-name/<str:category_name>/', FinanceCategoryGet.get_user_category_by_name, name='get_category_by_name'),
    path('categories/', FinanceCategoryView.as_view(), name='category_view'),


    path('incomes/change-account/', FinanceIncomePut.change_incomes_account, name='change_incomes_account'),
    path('incomes/change-accounts-on-delete/', FinanceIncomePut.change_incomes_account_on_delete, name='change_incomes_account_on_delete'),
    path('incomes/change-category/', FinanceIncomePut.change_incomes_category, name='change_incomes_category'),
    path('incomes/change-categories-on-delete/', FinanceIncomePut.change_incomes_category_on_delete, name='change_incomes_category_on_delete'),

    path('incomes/get-total-from-month/', FinanceIncomeGet.get_total_incomes_from_month, name='get_total_incomes_from_month'),
    path('incomes/get-all/<str:account_name>/', FinanceIncomeGet.get_incomes_for_user_from_date_range, name='get_incomes_for_user_from_dates_range'),

    path('incomes/account/<str:account_id>/', FinanceIncomeGet.get_incomes_by_account, name='get_incomes_by_account'),

    path('incomes/category/<str:category_id>/', FinanceIncomeGet.get_incomes_by_category, name='get_incomes_by_category'),
    
    path('incomes/<str:income_id>/', FinanceIncomeGet.get_income_from_user_by_id, name='get_income'),
    path('incomes/', FinanceIncomeView.as_view(), name='income_view'),


    path('expenses/change-account/', FinanceExpensePut.change_expenses_account, name='change_expenses_account'),
    path('expenses/change-accounts-on-delete/', FinanceExpensePut.change_expenses_account_on_delete, name='change_expenses_account_on_delete'),
    path('expenses/change-category/', FinanceExpensePut.change_expenses_category, name='change_expenses_category'),
    path('expenses/change-categories-on-delete/', FinanceExpensePut.change_expenses_category_on_delete, name='change_expenses_category_on_delete'),

    path('expenses/get-total-from-month/', FinanceExpenseGet.get_total_expenses_from_month, name='get_total_expenses_from_month'),
    path('expenses/get-total-from-month/<str:category_id>/', FinanceExpenseGet.get_total_expenses_from_month_by_category, name='get_total_expenses_from_month_by_category'),
    path('expenses/get-all/<str:account_name>/', FinanceExpenseGet.get_expenses_for_user_from_date_range, name='get_expenses_for_user_from_dates_range'),

    path('expenses/account/<str:account_id>/', FinanceExpenseGet.get_expenses_by_account, name='get_expenses_by_account'),

    path('expenses/category/<str:category_id>/', FinanceExpenseGet.get_expenses_by_category, name='get_expenses_by_category'),

    path('expenses/<str:expense_id>/', FinanceExpenseGet.get_expense_from_user_by_id, name='get_expense'),
    path('expenses/', FinanceExpenseView.as_view(), name='expense_view'),

    path('accounts/exclude-from-balance/', FinanceAccountPut.update_account_exclude_from_total_balance, name='change_exclude'),
    path('accounts/by-id/<str:account_id>/', FinanceAccountGet.get_account_from_user_by_id, name='get_account'),
    path('accounts/by-name/<str:account_name>/', FinanceAccountGet.get_user_account_by_name, name='get_account_by_name'),
    path('accounts/', FinanceAccountView.as_view(), name='account_view'),

    path('budgets/category/<str:category_id>/', FinanceBudgetGet.get_budget_from_user_by_category_id, name='get_budget_by_category'),
    path('budgets/<str:budget_id>/', FinanceBudgetGet.get_budget_from_user_by_id, name='get_budget'),
    path('budgets/', FinanceBudgetView.as_view(), name='budget_view'),

    path('credits/paid-for-month/mark/', FinanceCreditPut.mark_credits_as_paid_for_month, name='mark_credits_as_paid'),
    path('credits/<str:credit_id>/', FinanceCreditGet.get_credit_from_user_by_id, name='get_credit'),
    path('credits/', FinanceCreditView.as_view(), name='credit_view'),

    path('summaries/accounts-expenses/', FinanceSummariesGet.get_expenses_for_accounts_from_date_range, name='get_expenses_for_accounts_from_date_range'),
    path('summaries/accounts-incomes/', FinanceSummariesGet.get_incomes_for_accounts_from_date_range, name='get_incomes_for_accounts_from_date_range'),
    path('summaries/categories-expenses/', FinanceSummariesGet.get_expenses_for_categories_from_date_range, name='get_expenses_for_categories_from_date_range'),
    path('summaries/categories-incomes/', FinanceSummariesGet.get_incomes_for_categories_from_date_range, name='get_incomes_for_categories_from_date_range'),

    path('reccuring-expenses/<str:reccuring_expense_id>/', FinanceReccuringExpenseGet.get_reccuring_expense_from_user_by_id, name='get_reccuring_expense'),
    path('reccuring-expenses/', FinanceReccuringExpenseView.as_view(), name='reccuring_expenses_view'),

    path('dropdowns/categories/', FinanceCategoryGet.get_user_categories, name='get_user_categories'),
    path('dropdowns/accounts/', FinanceAccountGet.get_user_accounts, name='get_user_accounts'),
    path('dropdowns/days-of-month/', FinanceCreditGet.get_days_of_month, name='get_days_of_month')
]
