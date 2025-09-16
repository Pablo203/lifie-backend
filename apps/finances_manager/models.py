from django.db import models
from django.contrib.auth.models import User
import django.utils.timezone
import uuid

class FinanceCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=18)

    def __str__(self) -> str:
        return f'{self.name} - {self.user}'
    
class FinanceCurrency(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=150)
    symbol = models.CharField(max_length=5)

    def __str__(self) -> str:
        return f'{self.name} - {self.symbol}'
    
class FinanceAccount(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=300)
    exclude_from_total_balance = models.BooleanField(default=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts')
    color = models.CharField(max_length=18)
    currency = models.ForeignKey(FinanceCurrency, on_delete=models.SET_NULL, null=True, default=None)
    
    def __str__(self) -> str:
        return f'{self.name} - {self.user}'

class FinanceIncome(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='incomes')
    description = models.CharField(max_length=100, default='')
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE)
    account = models.ForeignKey(FinanceAccount, on_delete=models.CASCADE)
    date = models.DateField(default=django.utils.timezone.now)
    amount = models.DecimalField(decimal_places=2, max_digits=9)

    def __str__(self) -> str:
        return f'{self.user} - {self.category.name}'
    
class FinanceExpense(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses')
    description = models.CharField(max_length=100, default='')
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE)
    account = models.ForeignKey(FinanceAccount, on_delete=models.CASCADE)
    date = models.DateField(default=django.utils.timezone.now)
    amount = models.DecimalField(decimal_places=2, max_digits=9)
    is_reccuring_expense = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f'{self.user} - {self.category.name}'
    
class FinanceBudget(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budget')
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE)
    amount = models.DecimalField(decimal_places=2, max_digits=9)

    def __str__(self) -> str:
        return f'{self.user} - {self.category.name}'
    
class FinanceBudgetHistory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budget_history')
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE)
    budget = models.ForeignKey(FinanceBudget, on_delete=models.CASCADE)
    amount = models.DecimalField(decimal_places=2, max_digits=9)
    month = models.IntegerField()
    year = models.IntegerField()

    def __str__(self) -> str:
        return f'{self.user} - {self.category.name} for period {str(self.month).zfill(2)}.{self.year}'
    
class FinanceUserPreferences(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='finance_preferences')
    default_finance_category = models.ForeignKey(FinanceCategory, on_delete=models.SET_NULL, null=True)
    default_finance_account = models.ForeignKey(FinanceAccount, on_delete=models.SET_NULL, null=True)

    def __str__(self) -> str:
        return self.user.username
    
class FinanceCredit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='finances_credit')
    amount = models.DecimalField(decimal_places=2, max_digits=9)
    name = models.CharField(max_length=100)
    payments_left = models.IntegerField()
    account = models.ForeignKey(FinanceAccount, on_delete=models.CASCADE, null=True, default=None)
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE, null=True, default=None)
    is_paid_for_month = models.BooleanField(default=False)
    day_of_month_to_charge = models.IntegerField(default=10)

    def __str__(self) -> str:
        return f'{self.user.username} - {self.name} - day to charge {self.day_of_month_to_charge}'
    
class FinanceCreditPayment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='finances_credit_payments')
    credit = models.ForeignKey(FinanceCredit, on_delete=models.CASCADE, null=True)
    expense = models.ForeignKey(FinanceExpense, on_delete=models.CASCADE, null=True)
    date_of_payment = models.DateField()

    def __str__(self) -> str:
        return f'Credit {self.credit.name} for user {self.user.username} paid {self.date_of_payment}'

class FinanceReccuringExpense(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='finances_reccuring_expenses')
    amount = models.DecimalField(decimal_places=2, max_digits=9)
    name = models.CharField(max_length=100)
    account = models.ForeignKey(FinanceAccount, on_delete=models.CASCADE, null=True, default=None)
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE, null=True, default=None)
    day_of_month_to_charge = models.IntegerField(default=10)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f'{self.user.username} - {self.name} - day to charge {self.day_of_month_to_charge}'
    
class FinanceReccuringIncome(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='finances_reccuring_incomes')
    amount = models.DecimalField(decimal_places=2, max_digits=9)
    name = models.CharField(max_length=100)
    account = models.ForeignKey(FinanceAccount, on_delete=models.CASCADE, null=True, default=None)
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE, null=True, default=None)
    day_of_month_to_charge = models.IntegerField(default=10)
    add_everyday = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f'{self.user.username} - {self.name} - day to charge {self.day_of_month_to_charge}'
    
class FinanceAccountsTransfer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='finances_accounts_transfers')
    from_account = models.ForeignKey(FinanceAccount, on_delete=models.SET_NULL, null=True, default=None, related_name='finances_accounts_transfers_account_from')
    to_account = models.ForeignKey(FinanceAccount, on_delete=models.SET_NULL, null=True, default=None, related_name='finances_accounts_transfers_account_to')
    date_of_transfer = models.DateField(default=django.utils.timezone.now)
    amount_from = models.DecimalField(decimal_places=2, max_digits=9)
    amount_to = models.DecimalField(decimal_places=2, max_digits=9, null=True, default=None)

    def __str__(self) -> str:
        return f'Transfer from account {self.from_account} to {self.to_account} for {self.user} - {self.date_of_transfer}'