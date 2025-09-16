from ..models import Car, CarMechanicInvoice, ExpenseToInvoice
from datetime import datetime

from .car_expenses_services import CarInvoiceExpensesService
from .user_preferences_services import CarUserPreferencesService

from django.contrib.auth.models import User
import logging

logger = logging.getLogger('lifie_backend')

class CarMechanicInvoiceService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_car_mechanic_invoices_for_user(self, order_fields: list[str]) -> list[CarMechanicInvoice]:
        logger.info(f'Get car mechanic invoice for user {self.user}')
        query = CarMechanicInvoice.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)

        return query
    
    def get_car_mechanic_invoice_for_user_by_id(self, car_mechanic_invoice_id: str) -> CarMechanicInvoice:
        logger.info(f'Get car mechanic invoice for user {self.user} by id')
        return CarMechanicInvoice.objects.get(user=self.user, id=car_mechanic_invoice_id)

    def filter_car_mechanic_invoice_for_user_by_id(self, car_mechanic_invoice_id: str) -> CarMechanicInvoice:
        logger.info(f'Get car mechanic invoice for user {self.user} by id')
        return CarMechanicInvoice.objects.filter(user=self.user, id=car_mechanic_invoice_id)
    
    def create_car_mechanic_invoice_for_user(
            self,
            car: Car,
            date_of_invoice: datetime,
            city_of_invoice: str,
            seller_name: str,
            seller_address: str,
            seller_nip: str,
            invoice_number: str,
            price: float
        ) -> CarMechanicInvoice:
            logger.info(f'Create car mechanic invoice for user {self.user}')
            price_to_input = price

            if price == '' or price is None:
                price_to_input = 0
            invoice = CarMechanicInvoice.objects.create(
                user=self.user,
                car=car,
                date_of_invoice=date_of_invoice,
                city_of_invoice=city_of_invoice,
                seller_name=seller_name,
                seller_address=seller_address,
                seller_nip=seller_nip,
                invoice_number=invoice_number,
                total_price=price_to_input,
                total_from_positions=False
            )

            preferences = CarUserPreferencesService(self.user).get_user_preferences()

            if not preferences['add_invoice_to_expenses']:
                return invoice
            
            price_to_save = 0
            
            if price != '' and price is not None:
                price_to_save = price

            CarInvoiceExpensesService(self.user, invoice).create_expense_for_invoice(
                float(price_to_save),
                date_of_invoice
            )

            return invoice

    @staticmethod
    def update_car_mechanic_invoice(
        car_mechanic_invoice: CarMechanicInvoice,
        car: Car,
        date_of_invoice: datetime,
        city_of_invoice: str,
        seller_name: str,
        seller_address: str,
        seller_nip: str,
        invoice_number: str,
        price: float
    ) -> CarMechanicInvoice:
        logger.info(f'Update car mechanic invoice for car {car}')
        if not car_mechanic_invoice.total_from_positions:
            if price == '' or price is None:
                car_mechanic_invoice.total_price = 0
            else:
                if car_mechanic_invoice.total_price != price:
                    car_mechanic_invoice.total_from_positions = False
                car_mechanic_invoice.total_price = price

        car_mechanic_invoice.car = car
        car_mechanic_invoice.date_of_invoice=date_of_invoice
        car_mechanic_invoice.city_of_invoice=city_of_invoice
        car_mechanic_invoice.seller_name=seller_name
        car_mechanic_invoice.seller_address=seller_address
        car_mechanic_invoice.seller_nip=seller_nip
        car_mechanic_invoice.invoice_number=invoice_number
        car_mechanic_invoice.save()

        preferences = CarUserPreferencesService(car_mechanic_invoice.user).get_user_preferences()

        if not preferences['add_invoice_to_expenses']:
            return car_mechanic_invoice
        
        price_to_save = 0
            
        if price != '' and price is not None:
            price_to_save = price

        CarInvoiceExpensesService(car_mechanic_invoice.user, car_mechanic_invoice).update_expense_for_invoice(
            float(price_to_save),
            date_of_invoice
        )

        return car_mechanic_invoice

    def delete_car_mechanic_invoice_by_id(self, car_mechanic_invoice_id: str) -> bool:
        logger.info(f'Delete car mechanic invoice for user {self.user}')
        try:
            car_mechanic_invoice = CarMechanicInvoice.objects.get(id=car_mechanic_invoice_id, user=self.user)
            try:
                expense_to_invoice = ExpenseToInvoice.objects.get(invoice=car_mechanic_invoice)
                if expense_to_invoice.expense is not None:
                    expense_to_invoice.expense.delete()
                expense_to_invoice.delete()
            except ExpenseToInvoice.DoesNotExist:
                pass
            car_mechanic_invoice.delete()
            return True
        except CarMechanicInvoice.DoesNotExist:
            return False