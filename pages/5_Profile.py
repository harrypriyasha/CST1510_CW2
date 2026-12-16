
"""
pages/5_Profile.py - User profile and account management.
"""

import streamlit as st
import sqlite3
import time

from app_model.db import connect_database
from app_model.session import require_login, log_out
from app_model.users import get_user
from app_model.email_verification import generate_otp, send_otp, verify_otp


# Define a class to manage the user's profile and account information.
class ProfilePage:

    def __init__(self):
        """Initialise the profile page and retrieve the logged-in user."""

        # Retrieve the logged-in username from Streamlit session state.
        self.username = st.session_state["username"]
        self.user = None

        # Connect to the database and retrieve the user's information.
        conn = connect_database()

        try:
            self.user = get_user(conn, self.username)
        finally:
            conn.close()

    def update_profile(self, user_id, first_name, last_name, email):
        """Update the user's personal information in the database."""

        conn = connect_database()

        try:
            cur = conn.cursor()

            # Update the selected user's personal information using SQL placeholders.
            cur.execute(
                """
                UPDATE users
                SET first_name = ?,
                    last_name = ?,
                    email = ?
                WHERE id = ?
                """,
                (first_name, last_name, email, user_id)
            )

            conn.commit()

        finally:
            conn.close()

    def resend_otp(self, email):
        """Generate and send a new verification code."""

        otp = generate_otp()

        try:
            send_otp(email, otp)

            # Store the OTP, its expiry time and the number of attempts in session state.
            st.session_state["profile_otp"] = otp
            st.session_state["profile_otp_expiry"] = time.time() + 300
            st.session_state["profile_otp_attempts"] = 0

            st.success("A new verification code has been sent!")

        except Exception as e:
            st.error(f"Could not send verification email: {e}")

    def verify_new_email(self, user_id):
        """Verify the user's new email address using an OTP."""

        # Retrieve the pending profile changes from session state.
        pending = st.session_state.get("profile_pending")

        # Stop if there are no pending changes or they belong to another user.
        if not pending or pending["user_id"] != user_id:
            return

        st.divider()
        st.subheader("Verify Your New Email")

        st.write(
            f"A verification code has been sent to: "
            f"{pending['email']}"
        )

        entered_otp = st.text_input(
            "Enter your 6-digit verification code",
            key="profile_entered_otp"
        )

        if st.button("Verify Email"):

            # Check whether the OTP has expired.
            if time.time() > st.session_state["profile_otp_expiry"]:

                st.error(
                    "Your verification code has expired. "
                    "Please request a new one."
                )

            # Limit the number of incorrect verification attempts.
            elif st.session_state["profile_otp_attempts"] >= 5:

                st.error(
                    "Too many incorrect attempts. "
                    "Please request a new code."
                )

            else:

                # Check whether the entered OTP matches the generated OTP.
                ok, message = verify_otp(
                    entered_otp,
                    st.session_state["profile_otp"],
                    st.session_state["profile_otp_expiry"]
                )

                if ok:

                    try:
                        # Update the profile after successful email verification.
                        self.update_profile(
                            pending["user_id"],
                            pending["first_name"],
                            pending["last_name"],
                            pending["email"]
                        )

                        # Clear the pending changes and OTP information.
                        st.session_state.pop("profile_pending", None)
                        st.session_state.pop("profile_otp", None)
                        st.session_state.pop("profile_otp_expiry", None)
                        st.session_state.pop("profile_otp_attempts", None)
                        st.session_state.pop("profile_entered_otp", None)

                        # Clear the profile input fields from session state.
                        for key in [
                            f"profile_first_{user_id}",
                            f"profile_last_{user_id}",
                            f"profile_email_{user_id}"
                        ]:
                            st.session_state.pop(key, None)

                        st.success(
                            "Your email and profile have been updated!"
                        )

                        st.rerun()

                    except sqlite3.Error as e:
                        st.error(f"Could not update your profile: {e}")

                else:

                    # Increase the failed attempt count and calculate remaining attempts.
                    st.session_state["profile_otp_attempts"] += 1

                    remaining = (
                        5 - st.session_state["profile_otp_attempts"]
                    )

                    st.error(
                        f"Incorrect verification code. "
                        f"Attempts remaining: {remaining}"
                    )

        # Allow the user to request another verification code.
        if st.button("Resend Verification Code"):
            self.resend_otp(pending["email"])

    def edit_profile(self):
        """Display a dialog for editing the user's profile."""

        user = self.user

        @st.dialog("Edit Profile", width="large")
        def edit_dialog():

            st.write("Update your personal information below.")

            # Retrieve the user's database ID.
            user_id = user[0]

            # Display input fields containing the user's current information.
            first_name = st.text_input(
                "First Name",
                value=user[4],
                key=f"profile_first_{user_id}"
            )

            last_name = st.text_input(
                "Last Name",
                value=user[5],
                key=f"profile_last_{user_id}"
            )

            # Display the username as read-only because it cannot be changed here.
            st.text_input(
                "Username",
                value=user[1],
                disabled=True,
                key=f"profile_username_{user_id}"
            )

            email = st.text_input(
                "Email Address",
                value=user[6],
                key=f"profile_email_{user_id}"
            )

            if st.button("Save Changes", type="primary"):

                # Check that all required fields have been completed.
                if (
                    not first_name.strip()
                    or not last_name.strip()
                    or not email.strip()
                ):
                    st.error("Please complete all required fields.")

                elif "@" not in email or "." not in email:
                    st.error("Please enter a valid email address.")

                # If the email has changed, send an OTP to verify the new address.
                elif email.strip().lower() != user[6].lower():

                    new_email = email.strip().lower()
                    otp = generate_otp()

                    try:
                        send_otp(new_email, otp)

                        # Store the pending profile changes until email verification.
                        st.session_state["profile_pending"] = {
                            "user_id": user_id,
                            "first_name": first_name.strip(),
                            "last_name": last_name.strip(),
                            "email": new_email
                        }

                        # Store the OTP and its expiry time.
                        st.session_state["profile_otp"] = otp
                        st.session_state["profile_otp_expiry"] = (
                            time.time() + 300
                        )
                        st.session_state["profile_otp_attempts"] = 0

                        st.success(
                            "Verification code sent to your new email address!"
                        )

                    except Exception as e:
                        st.error(
                            f"Could not send verification email: {e}"
                        )

                # If the email has not changed, update the other profile details directly.
                else:

                    try:
                        self.update_profile(
                            user_id,
                            first_name.strip(),
                            last_name.strip(),
                            user[6]
                        )

                        st.success("Your profile has been updated!")

                        # Clear the previous input values from session state.
                        for key in [
                            f"profile_first_{user_id}",
                            f"profile_last_{user_id}",
                            f"profile_email_{user_id}"
                        ]:
                            st.session_state.pop(key, None)

                        st.rerun()

                    except sqlite3.Error as e:
                        st.error(f"Could not update your profile: {e}")

            # Display the email verification section when there are pending changes.
            self.verify_new_email(user_id)

            if st.button("Cancel"):
                st.rerun()

        edit_dialog()


    def display_header(self):
        """Display the profile heading and logout button."""

        # Divide the header into two columns for the heading and logout button.
        col1, col2 = st.columns([5, 1])

        with col1:
            st.title("My Profile")
            st.write(
                "Manage your personal information and account details."
            )

        with col2:
            if st.button("Log out", use_container_width=True):

                # Clear the user's login information and return to the Home page.
                log_out()
                st.switch_page("Home.py")

    def display_profile(self):
        """Display the user's personal information."""

        # Check whether the user's information was successfully retrieved.
        if self.user is None:
            st.warning("User information could not be found.")
            return

        with st.container(border=True):

            st.markdown("### Personal Information")
            st.caption("Your personal account details.")

            st.divider()

            # Arrange the profile details into two columns.
            col1, col2 = st.columns(2)

            with col1:
                st.caption("FIRST NAME")
                st.write(self.user[4])

                st.caption("USERNAME")
                st.write(self.user[1])

            with col2:
                st.caption("LAST NAME")
                st.write(self.user[5])

                st.caption("EMAIL ADDRESS")
                st.write(self.user[6])

            st.divider()

            # Open the profile editing dialog when the user clicks the button.
            if st.button("Edit Profile", type="primary"):
                self.edit_profile()

    def run(self):
        """Run the complete Profile page."""

        # Configure the page and check that the user is logged in.
        st.set_page_config(
            page_title="My Profile",
            layout="wide"
        )

        require_login()

        # Display the profile header and personal information.
        self.display_header()
        self.display_profile()


# Create the ProfilePage object and run the application when executed directly.
if __name__ == "__main__":
    page = ProfilePage()
    page.run()
