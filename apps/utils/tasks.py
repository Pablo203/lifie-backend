from celery import shared_task
from django.core.mail import send_mail

@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def send_email_task(self, subject: str, fallback_body: str, email_user: str, recipient_list: list[str], html_message) -> None:
    try:
        send_mail(subject, fallback_body, email_user, recipient_list, html_message=html_message)
    except Exception as exc:
        raise self.retry(exc=exc)