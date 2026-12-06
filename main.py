"""
main.py - Week 11: the home page. Register and log in here.

Run it: streamlit run main.py
"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user, update_password, is_valid_hash
from app_model.email_verification import generate_otp, send_otp, verify_otp
import time

st.set_page_config(page_title="PRIYA-SCOPE", layout="wide")

init_session()

# Registration progress
if "registration_step" not in st.session_state:
    st.session_state["registration_step"] = 1

if "registration_data" not in st.session_state:
    st.session_state["registration_data"] = {}

conn = connect_database()
create_user_table(conn)


# APPLICATION HEADER
st.image("assets/Banner.png", width=350)

st.markdown(
    "<p style='color: #D62828; font-weight: 600;'>"
    "COVID-19 DATA & ANALYTICS PLATFORM</p>",
    unsafe_allow_html=True)

st.caption("monitor. analyze. visualize. understand.")


if st.session_state["logged_in"]:

    st.subheader(f"Welcome, {st.session_state['username']}!")

    st.write(
        "Explore COVID-19 statistics, visualise trends "
        "and discover insights through data."
    )

    st.info("Use the menu on the left to access Data, Dashboard and Manage.")

    if st.button("Log out"):
        log_out()
        st.rerun()

else:
    
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    # LOGIN TAB
    with login_tab:
        
        st.subheader("Welcome! Please enter your login credentials.")
        st.write("If you do not have an account, please register.")
        
        if st.session_state.pop("password_reset_success", False):
            st.success("Your password has been reset successfully. You can now log in.")
            
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary")
        
        if st.button("Forgot Password?"):
            st.session_state["forgot_password_step"] = 1
            st.rerun()

        
        if st.session_state.get("forgot_password_step") == 1:
            st.subheader("Reset Your Password")

            reset_username = st.text_input("Enter your username")

            if st.button("Continue"):
                user = get_user(conn, reset_username.strip())

                if user is None:
                    st.error("No account found with that username.")

                else:
                    st.session_state["reset_username"] = reset_username.strip()
                    st.session_state["forgot_password_step"] = 2
                    st.rerun()
                    
        if st.session_state.get("forgot_password_step") == 2:
            st.subheader("Choose a Recovery Method")

            st.write("How would you like to recover your account?")

            if st.button("Verify using Email OTP"):
                st.session_state["forgot_password_step"] = 4
                st.rerun()

            if st.button("Answer my Security Question"):
                st.session_state["forgot_password_step"] = 3
                st.rerun()
        
        
        
        
        if st.session_state.get("forgot_password_step") == 3:
            st.subheader("Verify Your Identity")

            username = st.session_state["reset_username"]
            user = get_user(conn, username)

            st.write("Your security question:")
            st.info(user[8])

            security_answer = st.text_input(
                "Enter your answer",
                type="password")

            if st.button("Verify Answer"):
                if not security_answer.strip():
                    st.error("Please enter your security answer.")

                elif not is_valid_hash( security_answer.strip().casefold(), user[9]):
                    st.error("Incorrect answer. Please try again.")

                else:
                    st.session_state["forgot_password_step"] = 5
                    st.rerun()
                
        
        if st.session_state.get("forgot_password_step") == 4:

            st.subheader("Verify Your Recovery Email")

            username = st.session_state["reset_username"]
            user = get_user(conn, username)

            recovery_email = user[7]

            # Hide part of the email address
            email_name, email_domain = recovery_email.split("@")
            hidden_email = email_name[0] + "***@" + email_domain

            st.write(f"A verification code will be sent to: {hidden_email}")

            if "reset_otp" not in st.session_state:

                if st.button("Send Verification Code"):

                    otp = generate_otp()

                    try:
                        send_otp(recovery_email, otp)

                        st.session_state["reset_otp"] = otp
                        st.session_state["reset_otp_expiry"] = time.time() + 300
                        st.session_state["reset_otp_attempts"] = 0

                        st.success("Verification code sent!")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Could not send email: {e}")

            else:

                entered_otp = st.text_input("Enter your 6-digit verification code")

                if st.button("Verify Code"):

                    if time.time() > st.session_state["reset_otp_expiry"]:
                        st.error("Your code has expired. Please request a new one.")

                    elif st.session_state["reset_otp_attempts"] >= 5:
                        st.error("Too many incorrect attempts. Please request a new code.")

                    else:
                        ok, message = verify_otp(
                            entered_otp,
                            st.session_state["reset_otp"],
                            st.session_state["reset_otp_expiry"]
                        )

                        if ok:
                            st.session_state["forgot_password_step"] = 5
                            st.session_state.pop("reset_otp", None)
                            st.session_state.pop("reset_otp_expiry", None)
                            st.session_state.pop("reset_otp_attempts", None)
                            st.rerun()

                        else:
                            st.session_state["reset_otp_attempts"] += 1
                            st.error(
                                f"Incorrect code. Attempts remaining: "
                                f"{5 - st.session_state['reset_otp_attempts']}")
                            
                if st.button("Resend Verification Code", key="reset_resend_otp"):

                    otp = generate_otp()

                    try:
                        send_otp(recovery_email, otp)

                        st.session_state["reset_otp"] = otp
                        st.session_state["reset_otp_expiry"] = time.time() + 300
                        st.session_state["reset_otp_attempts"] = 0

                        st.success("A new verification code has been sent!")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Could not send email: {e}")
        
        
        if st.session_state.get("forgot_password_step") == 5:

            st.subheader("Create a New Password")

            new_password = st.text_input(
                "Enter your new password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm your new password",
                type="password"
            )

            if st.button("Reset Password"):

                if not new_password or not confirm_password:
                    st.error("Please complete both fields.")

                elif len(new_password) < 8:
                    st.error("Password must be at least 8 characters.")

                elif not any(char.isupper() for char in new_password):
                    st.error("Password must contain an uppercase letter.")

                elif not any(char.islower() for char in new_password):
                    st.error("Password must contain a lowercase letter.")

                elif not any(char.isdigit() for char in new_password):
                    st.error("Password must contain a number.")

                elif not any(not char.isalnum() for char in new_password):
                    st.error("Password must contain a symbol.")

                elif new_password != confirm_password:
                    st.error("The passwords do not match.")

                else:
                    username = st.session_state["reset_username"]

                    update_password(conn, username, new_password)

                    st.session_state["password_reset_success"] = True

                    st.session_state.pop("forgot_password_step", None)
                    st.session_state.pop("reset_username", None)
                    st.session_state.pop("reset_otp", None)
                    st.session_state.pop("reset_otp_expiry", None)
                    st.session_state.pop("reset_otp_attempts", None)

                    st.rerun()

        
        if submitted:
            ok, message = login_user(conn, username, password)

            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])
                st.rerun()
            else:
                st.error(message)
                
                
                
                
                
                

    # REGISTER TAB
    with register_tab:

        # STEP 1: PERSONAL DETAILS AND LOGIN CREDENTIALS
        if st.session_state["registration_step"] == 1:

            st.subheader("Personal Details and Login Credentials")
            st.write("Please enter your personal details and create your login credentials.")

            with st.form("registration_step_1"):

                data = st.session_state["registration_data"]

                first_name = st.text_input(
                    "First Name",
                    value=data.get("first_name", "")
                )

                last_name = st.text_input(
                    "Last Name",
                    value=data.get("last_name", "")
                )

                email = st.text_input(
                    "Email Address",
                    value=data.get("email", "")
                )

                new_name = st.text_input(
                    "Choose a Username",
                    value=data.get("username", "")
                )

                new_password = st.text_input(
                    "Create Password - should contain uppercase, lowercase, number and symbol",
                    type="password"
                )

                confirm = st.text_input(
                    "Confirm Password",
                    type="password"
                )
                
                submitted = st.form_submit_button("Continue")

            if submitted:

                if not all([
                    first_name.strip(),
                    last_name.strip(),
                    email.strip(),
                    new_name.strip(),
                    new_password,
                    confirm
                ]):
                    st.error("Please complete all fields.")
                
                elif get_user(conn, new_name.strip()) is not None:
                    st.error("This username is already taken. Please choose another.")

                elif "@" not in email or "." not in email:
                    st.error("Please enter a valid email address.")

                elif len(new_password) < 8:
                    st.error("Password must be at least 8 characters.")

                elif not any(char.isupper() for char in new_password):
                    st.error("Password must contain an uppercase letter.")

                elif not any(char.islower() for char in new_password):
                    st.error("Password must contain a lowercase letter.")

                elif not any(char.isdigit() for char in new_password):
                    st.error("Password must contain a number.")

                elif not any(not char.isalnum() for char in new_password):
                    st.error("Password must contain a symbol.")

                elif new_password != confirm:
                    st.error("The two passwords do not match.")

                else:
                    st.session_state["registration_data"] = {
                        "first_name": first_name,
                        "last_name": last_name,
                        "email": email,
                        "username": new_name,
                        "password": new_password,
                        "email_verified": False
                    }
                    st.session_state["registration_step"] = 2
                    st.rerun()
        
                # STEP 2: EMAIL VERIFICATION
        elif st.session_state["registration_step"] == 2:

            st.subheader("Verify Your Email Address")

            data = st.session_state["registration_data"]

            st.write(f"A verification code will be sent to: {data['email']}")

            # If the email was already verified, do not send another code.
            if data.get("email_verified", False):

                st.success("Your email address has already been verified.")

                if st.button("Continue to Account Recovery"):
                    st.session_state["registration_step"] = 3
                    st.rerun()

            else:

                # Send the first verification code
                if "email_otp" not in st.session_state:

                    if st.button("Send Verification Code"):

                        otp = generate_otp()

                        try:
                            send_otp(data["email"], otp)

                            st.session_state["email_otp"] = otp
                            st.session_state["otp_expiry"] = time.time() + 300
                            st.session_state["otp_attempts"] = 0

                            st.success("Verification code sent!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Could not send email: {e}")

                # Enter and verify the code
                else:

                    entered_otp = st.text_input(
                        "Enter your 6-digit verification code"
                    )

                    if st.button("Verify Email"):

                        if time.time() > st.session_state["otp_expiry"]:
                            st.error("Your code has expired. Please request a new one.")

                        elif st.session_state["otp_attempts"] >= 5:
                            st.error("Too many incorrect attempts. Please request a new code.")

                        else:
                            ok, message = verify_otp(
                                entered_otp,
                                st.session_state["email_otp"],
                                st.session_state["otp_expiry"]
                            )

                            if ok:
                                data["email_verified"] = True

                                del st.session_state["email_otp"]
                                del st.session_state["otp_expiry"]
                                del st.session_state["otp_attempts"]

                                st.success("Email verified successfully!")

                                st.session_state["registration_step"] = 3
                                st.rerun()

                            else:
                                st.session_state["otp_attempts"] += 1
                                st.error(
                                    f"Incorrect code. Attempts remaining: "
                                    f"{5 - st.session_state['otp_attempts']}"
                                )


                    # Resend a new verification code
                if st.button("Resend Verification Code"):

                    otp = generate_otp()

                    try:
                        send_otp(data["email"], otp)

                        st.session_state["email_otp"] = otp
                        st.session_state["otp_expiry"] = time.time() + 300
                        st.session_state["otp_attempts"] = 0
                        
                        st.success("A new verification code has been sent.")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Could not send email: {e}")
                
                if st.button("Back"):
                    st.session_state["registration_step"] = 1
                    st.rerun()

        # STEP 3: ACCOUNT RECOVERY
        elif st.session_state["registration_step"] == 3:

            st.subheader("Account Recovery")
            st.write("Set up your account recovery information.")

            data = st.session_state["registration_data"]

            recovery_option = st.radio(
                "Choose your recovery email option:",
                ["Use my registration email", "Enter a different recovery email"],
                key="recovery_option"
            )

            if recovery_option == "Use my registration email":
                recovery_email = data["email"]
                st.info(f"Recovery email: {recovery_email}")

            else:
                recovery_email = st.text_input(
                    "Enter your alternative recovery email",
                    key="recovery_email_input"
                )

            with st.form("registration_step_2"):

                security_question = st.selectbox(
                    "Choose a security question",
                    [
                        "What is your favourite colour?",
                        "Who is your favourite cartoon character?",
                        "What was the name of your first pet?"
                    ]
                )

                security_answer = st.text_input(
                    "Your answer - (type in lowercase)",
                    type="password"
                ).lower()

                col1, col2 = st.columns(2)

                with col1:
                    back = st.form_submit_button("Back")

                with col2:
                    continue_button = st.form_submit_button("Continue")

            if back:
                st.session_state["registration_step"] = 2
                st.rerun()

            if continue_button:

                if not recovery_email.strip() or not security_answer.strip():
                    st.error("Please complete all fields.")

                elif "@" not in recovery_email or "." not in recovery_email:
                    st.error("Please enter a valid recovery email.")

                else:
                    data["recovery_email"] = recovery_email
                    data["security_question"] = security_question
                    data["security_answer"] = security_answer

                    st.session_state["registration_step"] = 4
                    st.rerun()

        # STEP 4: REVIEW DETAILS
        elif st.session_state["registration_step"] == 4:

            st.subheader("Review Your Details")
            st.write("Please check your information before continuing.")

            data = st.session_state["registration_data"]

            st.markdown("### Personal Details")
            st.write(f"**First Name:** {data['first_name']}")
            st.write(f"**Last Name:** {data['last_name']}")
            st.write(f"**Email Address:** {data['email']}")
            st.write(f"**Username:** {data['username']}")

            st.markdown("### Account Recovery")
            st.write(f"**Recovery Email:** {data['recovery_email']}")
            st.write(f"**Security Question:** {data['security_question']}")

            st.caption("Your password and security answer are hidden for security.")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Back"):
                    st.session_state["registration_step"] = 3
                    st.rerun()

            with col2:
                if st.button("Continue"):
                    st.session_state["registration_step"] = 5
                    st.rerun()

        # STEP 5: REVIEW AND AGREEMENT
        elif st.session_state["registration_step"] == 5:

            st.subheader("Review & Agreement")

            st.write("Please review the following before creating your account.")

            st.markdown("### Privacy Notice")

            st.write("""
            Your personal information will be stored securely and used
            only for account management within this application.
            """)

            st.markdown("### Terms and Conditions")

            st.write("""
            By creating an account, you agree to provide accurate
            information, keep your login details private and use
            this application responsibly.
            """)

            accepted = st.checkbox(
                "I have read and agree to the Privacy Notice and Terms and Conditions."
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Back"):
                    st.session_state["registration_step"] = 4
                    st.rerun()

            with col2:
                if st.button("Create Account", type="primary"):

                    data = st.session_state["registration_data"]

                    if not accepted:
                        st.error("You must accept the Terms and Conditions.")

                    elif not data.get("email_verified", False):
                        st.error("Please verify your email before creating an account.")

                    else:

                        ok, message = register_user(
                            conn,
                            data["username"],
                            data["password"],
                            data["first_name"],
                            data["last_name"],
                            data["email"],
                            data["recovery_email"],
                            data["security_question"],
                            data["security_answer"],
                            True
                        )

                        if ok:
                            user = get_user(conn, data["username"])
                            log_in(user[1], user[3])

                            st.success(
                                "Registration successful! Your account has been created."
                            )

                            st.session_state["registration_step"] = 1
                            st.session_state["registration_data"] = {}

                            st.session_state.pop("recovery_option", None)
                            st.session_state.pop("recovery_email_input", None)

                            st.rerun()

                        else:
                            st.error(message)


conn.close()
