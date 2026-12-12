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


def booking_summary(booking):
    departure = booking.departure
    time = f" at {departure.start_time:%H:%M}" if departure.start_time else ""
    return f"{departure.trail.title}\nDate: {departure.date:%A %d %B %Y}{time}\nPeople: {booking.seats}\n"


def send_booking_emails(booking):
    title = booking.departure.trail.title
    if settings.TEAM_EMAILS:
        send(EmailMessage(
            subject=one_line(f"New booking from {booking.name}: {title}"),
            body=(
                f"{booking_summary(booking)}\nName: {booking.name}\nEmail: {booking.email}\n"
                f"Phone: {booking.phone}\n\n{booking.message}\n\nConfirm or cancel it in the admin.\n"
            ),
            to=settings.TEAM_EMAILS,
            reply_to=[booking.email],
        ))
    send(EmailMessage(
        subject=one_line(f"We got your booking request: {title}"),
        body=(
            f"{booking_summary(booking)}\nThis is not confirmed yet. Our team will contact you.\n"
            "No payment has been taken.\n"
        ),
        to=[booking.email],
        reply_to=settings.TEAM_EMAILS[:1],
    ))


def send_confirmation_email(booking):
    send(EmailMessage(
        subject=one_line(f"Booking confirmed: {booking.departure.trail.title}"),
        body=f"{booking_summary(booking)}\nYour place is confirmed. See you there!\n",
        to=[booking.email],
        reply_to=settings.TEAM_EMAILS[:1],
    ))
