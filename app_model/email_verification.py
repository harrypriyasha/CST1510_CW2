import smtplib
import secrets
import streamlit as st
import time

from email.message import EmailMessage

def generate_otp():
    """Generate a secure 6-digit verification code."""
    return str(secrets.randbelow(900000) + 100000)

def send_otp(receiver_email, otp):
    """Send an OTP verification email."""

    sender_email = st.secrets["email"]["sender"]
    app_password = st.secrets["email"]["app_password"]

    message = EmailMessage()
    message["Subject"] = "PRIYA-SCOPE - Email Verification"
    message["From"] = sender_email
    message["To"] = receiver_email

    message.set_content(
        f"""
        Hello,
        Welcome to PRIYA-SCOPE 

        Your verification code is: {otp}

        This code expires in 5 minutes.

        If you did not request this code, please ignore this email.
        """
    )

    # Connect securely to Gmail, authenticate the sender and send the OTP email.
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, app_password)
        server.send_message(message)
        

def verify_otp(entered_otp, generated_otp, expiry_time):
    """Check whether the entered OTP is correct and has not expired."""

    if time.time() > expiry_time:
        return False, "expired"

    if not secrets.compare_digest(entered_otp.strip(), generated_otp):
        return False, "incorrect"

    return True, "verified"

