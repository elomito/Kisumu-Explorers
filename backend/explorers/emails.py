"""Emails sent when someone submits the contact or reserve form."""
import logging

from django.conf import settings
from django.core.mail import EmailMessage

logger = logging.getLogger(__name__)


def one_line(text):
    return " ".join(text.split())


def send(message):
    # The inquiry is already saved, so a mail problem must not show the visitor an error
    try:
        message.send()
    except Exception:
        logger.exception("Could not send email: %s", message.subject)


def send_inquiry_emails(inquiry):
    about = inquiry.trail.title if inquiry.trail else "general question"
    if settings.TEAM_EMAILS:
        send(EmailMessage(
            subject=one_line(f"New inquiry from {inquiry.name}: {about}"),
            body=(
                f"Name: {inquiry.name}\nEmail: {inquiry.email}\nGroup size: {inquiry.group_size}\n"
                f"Adventure: {about}\n\n{inquiry.message}\n"
            ),
            to=settings.TEAM_EMAILS,
            reply_to=[inquiry.email],
        ))
    # Nothing the visitor typed goes in here, so the form cannot be used to send others spam
    subject = f"We got your request: {about}" if inquiry.trail else "We got your message"
    send(EmailMessage(
        subject=one_line(subject),
        body="Thank you for contacting Kisumu Explorers. Our team will reply to this address soon.\n",
        to=[inquiry.email],
        reply_to=settings.TEAM_EMAILS[:1],
    ))
