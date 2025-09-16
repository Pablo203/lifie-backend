from ..models import MechanicInvoicePosition, CarMechanicInvoice, ExpenseToInvoice
from django.contrib.auth.models import User
from ...utils.services.vat_services import VatService
from ...utils.services.general_services import is_valid_uuid
from uuid import UUID
import logging

logger = logging.getLogger('lifie_backend')

class CarInvoicePositionService:
    def __init__(self, user: User, invoice: CarMechanicInvoice) -> None:
        self.user = user
        self.invoice = invoice
        self.VAT_SERVICE = VatService()

    def get_positions_for_invoice(self) -> list[MechanicInvoicePosition]:
        return MechanicInvoicePosition.objects.filter(invoice=self.invoice).order_by('lp')

    def create_positions_for_invoice(self, positions) -> list[MechanicInvoicePosition]:
        logger.info(f'Create positions for new user {self.user}')
        bulk_create_positions = []

        for position in positions:
            bulk_create_positions.append(
                MechanicInvoicePosition(
                    user=self.user,
                    invoice=self.invoice,
                    amount=float(position['amount']),
                    price=float(position['price']),
                    vat=self.VAT_SERVICE.get_vat_by_id_or_none(position['vat']),
                    description=position['description'],
                    mechanic_symb=position['mechanic_symb'],
                    lp=int(position['lp'])
                )
            )
        
        positions = MechanicInvoicePosition.objects.bulk_create(bulk_create_positions)

        if self.invoice.total_price != 0:
            return positions
        
        total_positions_price = 0

        for position in positions:
            total_positions_price += float(position.price) * position.amount

        # Update invoice
        self.invoice.total_price = total_positions_price
        self.invoice.total_from_positions = True
        self.invoice.save()

        # Update invoice expense
        try:
            expense_to_invoice = ExpenseToInvoice.objects.get(invoice=self.invoice)
            if expense_to_invoice.expense is not None:
                expense_to_invoice.expense.amount = total_positions_price
                expense_to_invoice.expense.save()
        except ExpenseToInvoice.DoesNotExist:
            pass

        return positions
    
    def get_invoice_positions_ids(self) -> list[str]:
        invoice_positions = self.get_positions_for_invoice()
        positions_ids = []
        for position in invoice_positions:
            positions_ids.append(position.id)
        
        return positions_ids

    def update_positions_for_invoice(self, positions) -> list[MechanicInvoicePosition]:
        logger.info(f'Update positions for new user {self.user}')
        positions_ids = self.get_invoice_positions_ids()
        positions_ids_to_update = []
        positions_to_create = []

        for position in positions:
            if is_valid_uuid(position['id']):
                positions_ids_to_update.append(position['id'])
                positions_ids.remove(UUID(position['id']))
            else:
                positions_to_create.append(
                MechanicInvoicePosition(
                    user=self.user,
                    invoice=self.invoice,
                    amount=float(position['amount']),
                    price=float(position['price']),
                    vat= self.VAT_SERVICE.get_vat_by_id_or_none(position['vat']),
                    description=position['description'],
                    mechanic_symb=position['mechanic_symb'],
                    lp=int(position['lp'])
                )
            )
                
        total_price = self.get_total_price_from_positions()
            
        if len(positions_ids_to_update) > 0:
            existing_positions = MechanicInvoicePosition.objects.filter(id__in=positions_ids_to_update)
            for position in existing_positions:
                found_position = self.find_position_by_id(positions, position.id)
                if found_position == None:
                    continue

                total_price -= float(position.price) * position.amount

                position.amount = found_position['amount']
                position.price = found_position['price']
                position.vat = self.VAT_SERVICE.get_vat_by_id_or_none(found_position['vat'])
                position.description = found_position['description']
                position.mechanic_symb = found_position['mechanic_symb']
                position.lp = found_position['lp']

            fields_to_update = ['amount', 'price', 'vat', 'description', 'mechanic_symb', 'lp']
            MechanicInvoicePosition.objects.bulk_update(existing_positions, fields_to_update)

            existing_positions = MechanicInvoicePosition.objects.filter(id__in=positions_ids_to_update)
            for position in existing_positions:
                total_price += float(position.price) * position.amount

        if len(positions_to_create) > 0:
            created_positions = MechanicInvoicePosition.objects.bulk_create(positions_to_create)
            for position in created_positions:
                total_price += float(position.price) * position.amount

        if len(positions_ids) > 0:
            positions_to_delete = MechanicInvoicePosition.objects.filter(user=self.user, invoice=self.invoice, id__in=positions_ids)
            for position in positions_to_delete:
                total_price -= float(position.price) * position.amount
            positions_to_delete.delete()

        if not self.invoice.total_from_positions:
            return
        
        self.invoice.total_price = total_price
        self.invoice.save()

        try:
            expense_to_invoice = ExpenseToInvoice.objects.get(invoice=self.invoice)
            if expense_to_invoice.expense is not None:
                expense_to_invoice.expense.amount = total_price
                expense_to_invoice.expense.save()
        except ExpenseToInvoice.DoesNotExist:
            pass

    def get_total_price_from_positions(self):
        positions = MechanicInvoicePosition.objects.filter(invoice=self.invoice)
        total_price = 0

        for position in positions:
            total_price += float(position.price) * position.amount

        return total_price

    def find_position_by_id(self, positions, id):
        for position in positions:
            if UUID(position['id']) == id:
                return position
        return None