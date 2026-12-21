from celery import shared_task
from django.core.mail import EmailMultiAlternatives


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_email_task(subject, body, from_email, to, html=None):
    msg = EmailMultiAlternatives(subject, body, from_email, to)

    if html:
        msg.attach_alternative(html, "text/html")

    msg.send()
