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
    
class FinanceAccount(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=100)
    exclude_from_total_balance = models.BooleanField(default=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts')
    color = models.CharField(max_length=18)
    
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
        return f'{self.user} - {self.category.name} - {self.amount}'
    
class FinanceExpense(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses')
    description = models.CharField(max_length=100, default='')
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE)
    account = models.ForeignKey(FinanceAccount, on_delete=models.CASCADE)
    date = models.DateField(default=django.utils.timezone.now)
    amount = models.DecimalField(decimal_places=2, max_digits=9)

    def __str__(self) -> str:
        return f'{self.user} - {self.category.name} - {self.amount}'
    
class FinanceBudget(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budget')
    category = models.ForeignKey(FinanceCategory, on_delete=models.CASCADE)
    amount = models.DecimalField(decimal_places=2, max_digits=9)

    def __str__(self) -> str:
        return f'{self.user} - {self.category.name} - {self.amount}'
    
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