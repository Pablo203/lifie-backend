from django.contrib.auth.models import User
from ..models import Car, CarTicket
from datetime import datetime
from .car_expenses_services import CarTicketExpensesService
from .user_preferences_services import CarUserPreferencesService
from collections import defaultdict

import logging

from dateutil.relativedelta import relativedelta
from django.utils.timezone import now

from ..translations import tickets_translations
from django.template.loader import render_to_string
from lifie_backend.settings import EMAIL_HOST_USER
from ...authorization.services.user_service import GetUserService
from ...utils.tasks import send_email_task
from ...user_profile.services.user_profile_services import UserPreferencesService
from ...subscriptions.services.subscriptions_services import UserSubscriptionsService

logger = logging.getLogger('lifie_backend')

class CarTicketService:
    def __init__(self, user: User) -> None:
        self.user = user

    @staticmethod
    def send_expiring_ticket_notifications_for_users() -> None:
        current_date = now()
        dates_to_search = [
            current_date + relativedelta(months=1),
            current_date + relativedelta(weeks=2),
            current_date + relativedelta(weeks=1)
        ]
        tickets = CarTicket.objects.filter(date_to_pay__in=dates_to_search)
        grouped_tickets = defaultdict(list)

        for ticket in tickets:
            email = GetUserService().get_user_email(ticket.user)
            grouped_tickets[email].append(ticket)

        for email, tickets in grouped_tickets.items():
            user = GetUserService().get_user_by_email(email)
            have_subscription = UserSubscriptionsService(user).get_user_subscriptions()[0]['car']

            if not have_subscription:
                continue

            if len(tickets) == 0:
                continue

            user_prefrences = UserPreferencesService(user).get_user_preferences()
            lang = user_prefrences.preferences['language']

            template_name = f'email_ticket_reminder_template_{lang}.html'
            tickets_translation = tickets_translations.get(lang, tickets_translations['pl'])

            EMAIL_SUBJECT = tickets_translation['tickets_reminder_email_subject']
            FALLBACK_EMAIL_BODY = f'Hi, you have expiring ticket payment for car {ticket.car.name} with expiration date {ticket.date_to_pay.strftime('%d-%m-%Y')}'
            EMAIL_BODY = render_to_string(template_name, {
                'tickets': tickets,
            })

            send_email_task.delay(
                EMAIL_SUBJECT,
                FALLBACK_EMAIL_BODY,
                EMAIL_HOST_USER,
                [email],
                html_message=EMAIL_BODY
            )

    def get_car_tickets_for_user(self, order_fields: list[str]) -> list[CarTicket]:
        logger.info(f'Get cars tickets for user {self.user}')
        query = CarTicket.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)

        return query

    def filter_car_ticket_for_user_by_id(self, car_ticket_id: str) -> CarTicket:
        logger.info(f'Get car ticket for user {self.user} by id')
        return CarTicket.objects.filter(user=self.user, id=car_ticket_id)
    
    def pay_car_ticket(self, car_ticket: CarTicket, date_of_payment: datetime) -> CarTicket:
        logger.info(f'Pay car ticket {car_ticket.user}')
        car_ticket.is_paid=True
        car_ticket.date_of_payment=date_of_payment
        car_ticket.save()

        preferences = CarUserPreferencesService(self.user).get_user_preferences()

        if not preferences['add_ticket_to_expenses']:
            return car_ticket
        
        CarTicketExpensesService(car_ticket.user, car_ticket).create_expense_for_ticket(car_ticket.price, date_of_payment)
        return car_ticket
    
    def get_car_ticket_for_user_by_id(self, car_ticket_id: str) -> CarTicket:
        logger.info(f'Get car ticket for user {self.user} by id')
        return CarTicket.objects.get(user=self.user, id=car_ticket_id)
    
    def create_car_ticket_for_user(
            self,
            car: Car,
            price: float,
            date_of_ticket: datetime,
            date_to_pay: datetime,
        ) -> CarTicket:
            logger.info(f'Create car ticket for user {self.user}')
            return CarTicket.objects.create(
                user=self.user,
                car=car,
                price=price,
                date_of_ticket=date_of_ticket,
                date_to_pay=date_to_pay
            )

    @staticmethod
    def update_car_ticket_for_user(
        ticket: CarTicket,
        car: Car,
        price: float,
        date_of_ticket: datetime,
        date_to_pay: datetime,
    ) -> CarTicket:
        logger.info(f'Update car ticket for user {ticket.user}')
        ticket.car=car
        ticket.price=price
        ticket.date_of_ticket=date_of_ticket
        ticket.date_to_pay=date_to_pay
        ticket.save()
        return ticket
    
    def delete_car_ticket_by_id(self, car_ticket_id: str) -> bool:
        logger.info(f'Delete car ticket for user {self.user}')
        try:
            preferences = CarUserPreferencesService(self.user).get_user_preferences()
            car_ticket = CarTicket.objects.get(id=car_ticket_id, user=self.user)
            if preferences['add_ticket_to_expenses']:
                CarTicketExpensesService(self.user, car_ticket).delete_expense_for_ticket()
            car_ticket.delete()
            return True
        except CarTicket.DoesNotExist:
            return False