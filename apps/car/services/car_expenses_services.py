from ...finances_manager.services import FinanceExpenseService, FinanceCategoryService, \
    FinanceAccountService
from .user_preferences_services import CarUserPreferencesService
from ..models import ExpenseToFueling, ExpenseToInsurance, ExpenseToInvoice, CarFueling, \
    CarInsurance, CarMechanicInvoice, CarTicket, ExpenseToTicket
from django.contrib.auth.models import User
from datetime import datetime

class CarFuelingExpensesService:
    def __init__(self, user: User, fueling: CarFueling) -> None:
        self.user = user
        self.fueling = fueling
        self.car_user_preferences = CarUserPreferencesService(user).get_user_preferences()
        self.account = FinanceAccountService(user).get_account_by_id(
            self.car_user_preferences['fueling_finances_account']
        )
        self.category = FinanceCategoryService(user).get_category_by_id(
            self.car_user_preferences['fueling_finances_category']
        )

    def create_expense_for_fueling(
            self,
            amount: float,
            date: datetime
        ) -> ExpenseToFueling:
        expense = FinanceExpenseService(self.user).create_expense_for_user(
            self.car_user_preferences['fueling_expense_description'],
            self.category,
            amount,
            date,
            self.account
        )

        ExpenseToFueling.objects.create(expense=expense, fueling=self.fueling)

    def update_expense_for_fueling(
            self,
            amount: float,
            date: datetime
        ) -> ExpenseToFueling:
        try:
            expense_to_fueling = ExpenseToFueling.objects.get(fueling=self.fueling)
            expense = expense_to_fueling.expense

            expense.description = self.car_user_preferences['fueling_expense_description']
            expense.amount = amount
            expense.date = date
            expense.category = self.category
            expense.account = self.account

            expense.save()
            return expense_to_fueling
        except ExpenseToFueling.DoesNotExist:
            pass
    
    def delete_expense_for_fueling(self) -> None:
        try:
            expense_to_fueling = ExpenseToFueling.objects.get(fueling=self.fueling)
        except ExpenseToFueling.DoesNotExist:
            return

        if expense_to_fueling.expense is not None:
            expense_to_fueling.expense.delete()
        expense_to_fueling.delete()
        


class CarInsuranceExpensesService:
    def __init__(self, user: User, insurance: CarInsurance) -> None:
        self.user = user
        self.insurance = insurance
        self.car_user_preferences = CarUserPreferencesService(user).get_user_preferences()
        self.account = FinanceAccountService(user).get_account_by_id(
            self.car_user_preferences['insurance_finances_account']
        )
        self.category = FinanceCategoryService(user).get_category_by_id(
            self.car_user_preferences['insurance_finances_category']
        )

    def create_expense_for_insurance(
            self,
            amount: float,
            date: datetime
        ) -> ExpenseToInsurance:
        expense = FinanceExpenseService(self.user).create_expense_for_user(
            self.car_user_preferences['insurance_expense_description'],
            self.category,
            amount,
            date,
            self.account
        )

        ExpenseToInsurance.objects.create(expense=expense, insurance=self.insurance)

    def update_expense_for_insurance(
            self,
            amount: float,
            date: datetime
        ) -> ExpenseToInsurance:
        try:
            expense_to_insurance = ExpenseToInsurance.objects.get(insurance=self.insurance)
            expense = expense_to_insurance.expense

            expense.description = self.car_user_preferences['insurance_expense_description']
            expense.amount = amount
            expense.date = date
            expense.account = self.account
            expense.category = self.category

            expense.save()
            return expense_to_insurance
        except ExpenseToInsurance.DoesNotExist:
            pass
    
    def delete_expense_for_insurance(self) -> None:
        try:
            expense_to_insurance = ExpenseToInsurance.objects.get(insurance=self.insurance)
        except ExpenseToInsurance.DoesNotExist:
            return

        if expense_to_insurance.expense is not None:
            expense_to_insurance.expense.delete()
        expense_to_insurance.delete()

class CarTicketExpensesService:
    def __init__(self, user: User, ticket: CarTicket) -> None:
        self.user = user
        self.ticket = ticket
        self.car_user_preferences = CarUserPreferencesService(user).get_user_preferences()
                
        self.account = FinanceAccountService(user).get_account_by_id(
            self.car_user_preferences['ticket_finances_account']
        )
        self.category = FinanceCategoryService(user).get_category_by_id(
            self.car_user_preferences['ticket_finances_category']
        )

    def create_expense_for_ticket(
            self,
            amount: float,
            date: datetime
        ) -> ExpenseToTicket:
        expense = FinanceExpenseService(self.user).create_expense_for_user(
            self.car_user_preferences['ticket_expense_description'],
            self.category,
            amount,
            date,
            self.account
        )

        ExpenseToTicket.objects.create(expense=expense, ticket=self.ticket)

    def update_expense_for_ticket(
            self,
            amount: float,
            date: datetime
        ) -> ExpenseToInvoice:
        expense_to_ticket = ExpenseToTicket.objects.get(ticket=self.ticket)
        expense = expense_to_ticket.expense

        expense.description = self.car_user_preferences['ticket_expense_description']
        expense.amount = amount
        expense.date = date

        expense.save()
        return expense_to_ticket
    
    def delete_expense_for_ticket(self) -> None:
        try:
            expense_to_ticket = ExpenseToTicket.objects.get(ticket=self.ticket)
        except ExpenseToTicket.DoesNotExist:
            return

        if expense_to_ticket.expense is not None:
                expense_to_ticket.expense.delete()
        expense_to_ticket.delete()

class CarInvoiceExpensesService:
    def __init__(self, user: User, invoice: CarMechanicInvoice) -> None:
        self.user = user
        self.invoice = invoice
        self.car_user_preferences = CarUserPreferencesService(user).get_user_preferences()
        
        self.account = FinanceAccountService(user).get_account_by_id(
            self.car_user_preferences['invoice_finances_account']
        )
        self.category = FinanceCategoryService(user).get_category_by_id(
            self.car_user_preferences['invoice_finances_category']
        )

    def create_expense_for_invoice(
            self,
            amount: float,
            date: datetime
        ) -> ExpenseToInvoice:
        expense = FinanceExpenseService(self.user).create_expense_for_user(
            self.car_user_preferences['invoice_expense_description'],
            self.category,
            amount,
            date,
            self.account
        )

        ExpenseToInvoice.objects.create(expense=expense, invoice=self.invoice)

    def update_expense_for_invoice(
            self,
            amount: float,
            date: datetime
        ) -> ExpenseToInvoice:
        expense_to_invoice = ExpenseToInvoice.objects.get(invoice=self.invoice)
        expense = expense_to_invoice.expense

        expense.description = self.car_user_preferences['invoice_expense_description']
        expense.amount = amount
        expense.date = date

        expense.save()
        return expense_to_invoice
    
    def delete_expense_for_invoice(self) -> None:
        try:
            expense_to_invoice = ExpenseToInvoice.objects.get(invoice=self.invoice)
        except ExpenseToInvoice.DoesNotExist:
            return

        if expense_to_invoice.expense is not None:
                expense_to_invoice.expense.delete()
        expense_to_invoice.delete()