from django.db import models
from django.contrib.auth.models import User
import django.utils.timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
import datetime
from ..utils.services import CryptoService
from ..utils.models import Vat
from ..finances_manager.models import FinanceAccount, FinanceCategory, FinanceExpense

def current_year():
    return datetime.date.today().year

class CarFuelType(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=200)

    def __str__(self) -> str:
        return self.name
    
class CarStationFuelType(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=50)

    def __str__(self) -> str:
        return self.name

class CarBrand(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=50)

    def __str__(self) -> str:
        return self.name
    
class CarMileageUnit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=50)

    def __str__(self) -> str:
        return self.name

class Car(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cars')
    brand = models.ForeignKey(CarBrand, on_delete=models.SET_NULL, null=True, default=None)
    model = models.CharField(max_length=150)
    year = models.IntegerField(
        validators=[
            MinValueValidator(1900),
            MaxValueValidator(current_year() + 1)
        ],
        default=current_year)
    name = models.CharField(max_length=150)
    encrypted_registration = models.TextField(default='')
    encrypted_vin = models.TextField(default='')
    fuel_type = models.ForeignKey(CarFuelType, on_delete=models.SET_NULL, null=True, default=None)
    mileage_unit = models.ForeignKey(CarMileageUnit, on_delete=models.SET_NULL, null=True, default=None)
    mileage = models.FloatField(default=0)
    power = models.IntegerField(default=0)
    engine_size = models.IntegerField(default=0)

    @property
    def vin(self):
        return CryptoService().decrypt_data(self.encrypted_vin)
    
    @property
    def registration(self):
        return CryptoService().decrypt_data(self.encrypted_registration)
    
    @vin.setter
    def vin(self, value):
        self.encrypted_vin = CryptoService().encrypt_data(value)
    
    @registration.setter
    def registration(self, value):
        self.encrypted_registration = CryptoService().encrypt_data(value)
    
    def __str__(self) -> str:
        return f'{self.name} - {self.brand} {self.model}'
    
class CarFueling(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='car_fueling')
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    price_per_liter = models.DecimalField(decimal_places=2, max_digits=9)
    liters = models.DecimalField(decimal_places=2, max_digits=9)
    total_price = models.DecimalField(decimal_places=2, max_digits=9)
    distance_travelled = models.DecimalField(decimal_places=2, max_digits=9)
    old_mileage = models.DecimalField(decimal_places=2, max_digits=9, default=0)
    new_mileage = models.DecimalField(decimal_places=2, max_digits=9, default=0)
    date_of_fueling = models.DateField()
    time_of_fueling = models.TimeField()

    def __str__(self) -> str:
        return f'{self.car} - {self.date_of_fueling} {self.time_of_fueling}'

class CarInsurance(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='car_insurance')
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    insurer = models.CharField(max_length=200, default='')
    date_from = models.DateField(default=django.utils.timezone.now)
    date_to = models.DateField(default=django.utils.timezone.now)
    oc = models.BooleanField(default=True)
    ac = models.BooleanField(default=False)
    nnw = models.BooleanField(default=False)
    assistance = models.BooleanField(default=False)
    amount = models.DecimalField(decimal_places=2, max_digits=9)
    insurance_number = models.CharField(max_length=100, default='')
    phone_number = models.CharField(max_length=16, default='')

    def __str__(self) -> str:
        return f'{self.car} - from {self.date_from} to {self.date_to}'
    
class CarInspection(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='car_inspection')
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    date_of_inspection = models.DateField(default=django.utils.timezone.now)
    expiry_date = models.DateField(default=django.utils.timezone.now)
    
    def __str__(self) -> str:
        return f'{self.car} - {self.expiry_date}'

class CarMechanicInvoice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='car_mechanic_invoice')
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    date_of_invoice = models.DateField(default=django.utils.timezone.now)
    city_of_invoice = models.CharField(max_length=120)
    seller_name = models.CharField(max_length=200)
    seller_address = models.CharField(max_length=200)
    seller_nip = models.CharField(max_length=10)
    invoice_number = models.CharField(max_length=50)
    total_price = models.DecimalField(decimal_places=2, max_digits=9, default=0)
    total_from_positions = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.invoice_number
    
class CarTicket(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='car_ticket')
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    price = models.DecimalField(decimal_places=2, max_digits=9, default=0)
    date_of_ticket = models.DateField(default=django.utils.timezone.now)
    date_of_payment = models.DateField(default=None, null=True)
    date_to_pay = models.DateField(default=django.utils.timezone.now)
    is_paid = models.BooleanField(default=False)
    

class MechanicInvoicePosition(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mechanic_invoice_position')
    invoice = models.ForeignKey(CarMechanicInvoice, on_delete=models.CASCADE)
    amount = models.FloatField(default=1)
    price = models.DecimalField(decimal_places=2, max_digits=9, default=0)
    vat = models.ForeignKey(Vat, on_delete=models.SET_NULL, null=True, default=None)
    description = models.CharField(max_length=200, default='')
    mechanic_symb = models.CharField(max_length=200, default='')
    lp = models.IntegerField(default=1)

    def __str__(self) -> str:
        return f'{self.invoice.invoice_number} - {self.description}'
    
class CarUserPrefrences(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='car_prefrences')
    add_fueling_to_expenses = models.BooleanField(default=False)
    fueling_expense_description = models.CharField(max_length=100, default='')
    fueling_finances_account = models.ForeignKey(FinanceAccount, on_delete=models.SET_NULL, null=True, related_name='fueling_account', default=None)
    fueling_finances_category = models.ForeignKey(FinanceCategory, on_delete=models.SET_NULL, null=True, related_name='fueling_category', default=None)
    
    add_insurance_to_expenses = models.BooleanField(default=False)
    insurance_expense_description = models.CharField(max_length=100, default='')
    insurance_finances_account = models.ForeignKey(FinanceAccount, on_delete=models.SET_NULL, null=True, related_name='insurance_account', default=None)
    insurance_finances_category = models.ForeignKey(FinanceCategory, on_delete=models.SET_NULL, null=True, related_name='insurance_category', default=None)

    add_invoice_to_expenses = models.BooleanField(default=False)
    invoice_expense_description = models.CharField(max_length=100, default='')
    invoice_finances_account = models.ForeignKey(FinanceAccount, on_delete=models.SET_NULL, null=True, related_name='invoice_account', default=None)
    invoice_finances_category = models.ForeignKey(FinanceCategory, on_delete=models.SET_NULL, null=True, related_name='invoice_category', default=None)

    add_ticket_to_expenses = models.BooleanField(default=False)
    ticket_expense_description = models.CharField(max_length=100, default='')
    ticket_finances_account = models.ForeignKey(FinanceAccount, on_delete=models.SET_NULL, null=True, related_name='ticket_account', default=None)
    ticket_finances_category = models.ForeignKey(FinanceCategory, on_delete=models.SET_NULL, null=True, related_name='ticket_category', default=None)


    def __str__(self) -> str:
        return self.user.username
    
class ExpenseToTicket(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    expense = models.ForeignKey(FinanceExpense, on_delete=models.SET_NULL, null=True, default=None, related_name='ticket_expense')
    ticket = models.ForeignKey(CarTicket, on_delete=models.SET_NULL, null=True, default=None, related_name='ticket_car')

class ExpenseToFueling(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    expense = models.ForeignKey(FinanceExpense, on_delete=models.SET_NULL, null=True, default=None, related_name='fueling_expense')
    fueling = models.ForeignKey(CarFueling, on_delete=models.SET_NULL, null=True, default=None, related_name='fueling_car')

class ExpenseToInsurance(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    expense = models.ForeignKey(FinanceExpense, on_delete=models.SET_NULL, null=True, default=None, related_name='insurance_expense')
    insurance = models.ForeignKey(CarInsurance, on_delete=models.SET_NULL, null=True, default=None, related_name='insurance_car')

class ExpenseToInvoice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    expense = models.ForeignKey(FinanceExpense, on_delete=models.SET_NULL, null=True, default=None, related_name='invoice_expense')
    invoice = models.ForeignKey(CarMechanicInvoice, on_delete=models.SET_NULL, null=True, default=None, related_name='invoice_car')