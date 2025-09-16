from django.contrib import admin
from .models import FinanceCategory, FinanceIncome, \
    FinanceAccount, FinanceExpense, FinanceUserPreferences, \
    FinanceBudget, FinanceCredit, FinanceReccuringExpense

# Register your models here.
admin.site.register(FinanceCategory)
admin.site.register(FinanceIncome)
admin.site.register(FinanceExpense)
admin.site.register(FinanceAccount)
admin.site.register(FinanceUserPreferences)
admin.site.register(FinanceBudget)
admin.site.register(FinanceCredit)
admin.site.register(FinanceReccuringExpense)