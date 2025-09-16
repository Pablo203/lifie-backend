from ..models import Car, CarInspection
from datetime import datetime
from django.contrib.auth.models import User
import logging
from dateutil.relativedelta import relativedelta
from django.utils.timezone import now

from ..translations import inspections_translations
from django.template.loader import render_to_string
from lifie_backend.settings import EMAIL_HOST_USER
from ...authorization.services.user_service import GetUserService
from ...utils.tasks import send_email_task
from ...user_profile.services.user_profile_services import UserPreferencesService
from ...subscriptions.services.subscriptions_services import UserSubscriptionsService

logger = logging.getLogger('lifie_backend')

class CarInspectionService:
    def __init__(self, user: User) -> None:
        self.user = user
    
    @staticmethod
    def send_expiring_inspection_notifications_for_users() -> None:
        current_date = now()
        dates_to_search = [
            current_date + relativedelta(months=1),
            current_date + relativedelta(weeks=2),
            current_date + relativedelta(weeks=1)
        ]
        inspections = CarInspection.objects.filter(expiry_date__in=dates_to_search)

        for inspection in inspections:
            email = GetUserService().get_user_email(inspection.user)
            user = GetUserService().get_user_by_email(email)

            # have_subscription = UserSubscriptionsService(user).get_user_subscriptions()[0]['car']

            # if not have_subscription:
            #     continue

            user_prefrences = UserPreferencesService(user).get_user_preferences()
            lang = user_prefrences.preferences['language']
            template_name = f'email_inspection_reminder_template_{lang}.html'
            inspections_translation = inspections_translations.get(lang, inspections_translations['pl'])
            car_name = inspection.car.name
            expiration_date = inspection.expiry_date

            EMAIL_SUBJECT = inspections_translation['inspection_reminder_email_subject']
            FALLBACK_EMAIL_BODY = f'Hi, you have upcoming inspection for car {inspection.car.name}'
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

    def get_current_car_inspection(self, car: Car) -> CarInspection:
        return CarInspection.objects.filter(car=car).order_by('-expiry_date').first()

    def get_car_inspections_for_user(self, order_fields: list[str]) -> list[CarInspection]:
        logger.info(f'Get cars inspections for user {self.user}')
        query = CarInspection.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)

        return query
    
    def get_car_inspection_for_user_by_id(self, car_inspection_id: str) -> CarInspection:
        logger.info(f'Get car inspection for user {self.user} by id')
        return CarInspection.objects.get(user=self.user, id=car_inspection_id)

    def filter_car_inspection_for_user_by_id(self, car_inspection_id: str) -> CarInspection:
        logger.info(f'Get car inspection for user {self.user} by id')
        return CarInspection.objects.filter(user=self.user, id=car_inspection_id)
    
    def create_car_inspection_for_user(
            self,
            car: Car,
            date_of_inspection: datetime,
            expiry_date: datetime
        ) -> CarInspection:
            logger.info(f'Create car inspection for user {self.user}')
            return CarInspection.objects.create(
                user=self.user,
                car=car,
                date_of_inspection=date_of_inspection,
                expiry_date=expiry_date
            )

    @staticmethod
    def update_car_inspection(
        car_inspection: CarInspection,
        car: Car,
        date_of_inspection: datetime,
        expiry_date: datetime
    ) -> CarInspection:
        logger.info(f'Update car inspection for car {car}')
        car_inspection.car = car
        car_inspection.date_of_inspection = date_of_inspection
        car_inspection.expiry_date = expiry_date
        car_inspection.save()
        return car_inspection

    def delete_car_inspection_by_id(self, car_inspection_id: str) -> bool:
        logger.info(f'Delete car inspection for user {self.user}')
        try:
            car_inpsection = CarInspection.objects.get(id=car_inspection_id, user=self.user)
            car_inpsection.delete()
            return True
        except CarInspection.DoesNotExist:
            return False