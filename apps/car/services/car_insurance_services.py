from ..models import Car, CarInsurance
from datetime import datetime
from django.contrib.auth.models import User
from .car_expenses_services import CarInsuranceExpensesService
from .user_preferences_services import CarUserPreferencesService
from ...utils.services import FileService
import logging

from dateutil.relativedelta import relativedelta
from django.utils.timezone import now

from ..translations import insurances_translations
from django.template.loader import render_to_string
from lifie_backend.settings import EMAIL_HOST_USER
from ...authorization.services.user_service import GetUserService
from ...utils.tasks import send_email_task
from ...user_profile.services.user_profile_services import UserPreferencesService
from ...subscriptions.services.subscriptions_services import UserSubscriptionsService

logger = logging.getLogger('lifie_backend')

class CarInsuranceService:
    def __init__(self, user: User) -> None:
        self.user = user

    @staticmethod
    def send_expiring_insurance_notifications_for_users() -> None:
        current_date = now()
        dates_to_search = [
            current_date + relativedelta(months=1),
            current_date + relativedelta(weeks=2),
            current_date + relativedelta(weeks=1)
        ]
        insurances = CarInsurance.objects.filter(date_to__in=dates_to_search)

        for insurance in insurances:
            email = GetUserService().get_user_email(insurance.user)
            user = GetUserService().get_user_by_email(email)

            have_subscription = UserSubscriptionsService(user).get_user_subscriptions()[0]['car']

            if not have_subscription:
                continue

            user_prefrences = UserPreferencesService(user).get_user_preferences()
            lang = user_prefrences.preferences['language']
            template_name = f'email_insurance_reminder_template_{lang}.html'
            insurances_translation = insurances_translations.get(lang, insurances_translations['pl'])
            car_name = insurance.car.name
            expiration_date = insurance.date_to

            EMAIL_SUBJECT = insurances_translation['insurances_reminder_email_subject']
            FALLBACK_EMAIL_BODY = f'Hi, you have expiring insurance for car {insurance.car.name}'
            EMAIL_BODY = render_to_string(template_name, {
                'car_name': car_name,
                'expiration_date': expiration_date
            })

            send_email_task.delay(
                EMAIL_SUBJECT,
                FALLBACK_EMAIL_BODY,
                EMAIL_HOST_USER,
                [email],
                html_message=EMAIL_BODY
            )

    def get_current_car_insurance(self, car: Car) -> CarInsurance:
        return CarInsurance.objects.filter(car=car).order_by('-date_to').first()

    def get_car_insurance_for_user(self, order_fields: list[str]) -> list[CarInsurance]:
        logger.info(f'Get cars insurances for user {self.user}')
        query = CarInsurance.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)

        return query
    
    def get_car_insurance_for_user_by_id(self, car_insurance_id: str) -> CarInsurance:
        logger.info(f'Get car insurance for user {self.user} by id')
        return CarInsurance.objects.get(user=self.user, id=car_insurance_id)

    def filter_car_insurance_for_user_by_id(self, car_insurance_id: str) -> CarInsurance:
        logger.info(f'Get car insurance for user {self.user} by id')
        return CarInsurance.objects.filter(user=self.user, id=car_insurance_id)
    
    def create_car_insurance_for_user(
            self,
            car: Car,
            insurer: str,
            date_from: datetime,
            date_to: datetime,
            oc: bool,
            ac: bool,
            nnw: bool,
            assistance: bool,
            amount: float,
            insurance_number: str,
            phone_number: str
        ) -> CarInsurance:
            logger.info(f'Create car insurance for user {self.user}')
            insurance = CarInsurance.objects.create(
                user=self.user,
                car=car,
                insurer=insurer,
                date_from=date_from,
                date_to=date_to,
                oc=oc,
                ac=ac,
                nnw=nnw,
                assistance=assistance,
                amount=amount,
                insurance_number=insurance_number,
                phone_number=phone_number
            )

            preferences = CarUserPreferencesService(self.user).get_user_preferences()

            if not preferences['add_insurance_to_expenses']:
                return insurance

            CarInsuranceExpensesService(self.user, insurance).create_expense_for_insurance(
                float(amount),
                date_from
            )

            return insurance

    @staticmethod
    def update_car_insurance(
        car_insurance: CarInsurance,
        car: Car,
        insurer: str,
        date_from: datetime,
        date_to: datetime,
        oc: bool,
        ac: bool,
        nnw: bool,
        assistance: bool,
        amount: float,
        insurance_number: str,
        phone_number: str
    ) -> CarInsurance:
        logger.info(f'Update car insurance for car {car}')
        car_insurance.car = car
        car_insurance.insurer = insurer
        car_insurance.date_from = date_from
        car_insurance.date_to = date_to
        car_insurance.oc = oc
        car_insurance.ac = ac
        car_insurance.nnw = nnw
        car_insurance.assistance = assistance
        car_insurance.amount = amount
        car_insurance.insurance_number = insurance_number
        car_insurance.phone_number = phone_number
        car_insurance.save()

        preferences = CarUserPreferencesService(car_insurance.user).get_user_preferences()

        if not preferences['add_insurance_to_expenses']:
            return car_insurance

        CarInsuranceExpensesService(car_insurance.user, car_insurance).update_expense_for_insurance(
            float(amount),
            date_from
        )

        return car_insurance

    def delete_car_insurance_by_id(self, car_insurance_id: str) -> bool:
        logger.info(f'Delete car insurance for user {self.user}')
        try:
            preferences = CarUserPreferencesService(self.user).get_user_preferences()
            car_insurance = CarInsurance.objects.get(id=car_insurance_id, user=self.user)
            FileService(None, car_insurance_id).delete_file_from_object()
            if preferences['add_insurance_to_expenses']:
                CarInsuranceExpensesService(self.user, car_insurance).delete_expense_for_insurance()
            car_insurance.delete()
            return True
        except CarInsurance.DoesNotExist:
            return False
        