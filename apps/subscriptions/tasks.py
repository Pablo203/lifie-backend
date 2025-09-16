from datetime import date, timedelta

from celery import shared_task
from celery.schedules import crontab

from django.core.mail import send_mail
from django.template.loader import render_to_string

from lifie_backend.celery import app
from lifie_backend.settings import EMAIL_HOST_USER

from ..authorization.services.user_service import GetUserService
from .models import UserSubscriptions, SubscriptionStatus

@shared_task
def send_subscription_expire_email_notification():
    expiry_week_from_now = date.today() + timedelta(weeks=1)
    status_cancelled = SubscriptionStatus.objects.get(name='cancelled')

    user_subscriptions = UserSubscriptions.objects.filter(
        subscription_expires=expiry_week_from_now,
        subscription_status=status_cancelled
    )

    email_subject = 'Expiring subscripiton'
    email_body = render_to_string('email_subscription_expire_reminder.html', {
        'username': ''
    })

    for user_subscription in user_subscriptions:
        user = user_subscription.user
        email = GetUserService().get_user_email(user)
        email_body = render_to_string('email_subscription_expire_reminder.html', {
            'username': user.username
        })
        send_mail(email_subject, email_body, EMAIL_HOST_USER, [email])

app.conf.beat_schedule = {
    'send-subscription-expire-email-notification-data-every-1-minutes': {
        'task': 'apps.subscriptions.tasks.send_subscription_expire_email_notification',
        'schedule': crontab(minute='0', hour='0'),
    },
}