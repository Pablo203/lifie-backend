from celery import shared_task
from celery.schedules import crontab

from .services import CarInspectionService, CarInsuranceService, CarTicketService

import logging

from django.utils.timezone import now

from lifie_backend.celery import app

logger = logging.getLogger('lifie_backend')

@shared_task
def send_notification_about_expiring_inspection() -> None:
    logger.info('Task: send_notification_about_expiring_inspection')
    CarInspectionService.send_expiring_inspection_notifications_for_users()

@shared_task
def send_notification_about_expiring_insurance() -> None:
    logger.info('Task: send_notification_about_expiring_insurance')
    CarInsuranceService.send_expiring_insurance_notifications_for_users()

@shared_task
def send_notification_about_expiring_tickets() -> None:
    logger.info('Task: send_notification_about_expiring_tickets')
    CarTicketService.send_expiring_ticket_notifications_for_users()
    

app.conf.beat_schedule = {
    'send-notification-about-expiring-inspection': {
        'task': 'apps.car.tasks.send_notification_about_expiring_inspection',
        'schedule': crontab(minute=0, hour=0)
    },
    'send-notification-about-expiring-insurance': {
        'task': 'apps.car.tasks.send_notification_about_expiring_insurance',
        'schedule': crontab(minute=0, hour=0)
    },
    'send-notification-about-expiring-tickets': {
        'task': 'apps.car.tasks.send_notification_about_expiring_tickets',
        'schedule': crontab(minute=0, hour=0)
    }
}