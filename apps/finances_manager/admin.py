from django.contrib import admin
from .models import FinanceCategory, FinanceIncome, \
    FinanceAccount, FinanceExpense, FinanceUserPreferences, \
    FinanceBudget, FinanceCredit, FinanceReccuringExpense, \
    FinanceAccountsTransfer, FinanceBudgetHistory, FinanceCreditPayment, \
    FinanceCurrency

# Register your models here.
admin.site.register(FinanceCurrency)
admin.site.register(FinanceCategory)
admin.site.register(FinanceIncome)
admin.site.register(FinanceExpense)
admin.site.register(FinanceAccount)
admin.site.register(FinanceUserPreferences)
admin.site.register(FinanceBudget)
admin.site.register(FinanceBudgetHistory)
admin.site.register(FinanceCredit)
admin.site.register(FinanceCreditPayment)
admin.site.register(FinanceReccuringExpense)
admin.site.register(FinanceAccountsTransfer)
