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
from app_model.records import get_all_records, load_csv, count_records
from pathlib import Path
import time
import plotly.express as px

# Configure the Streamlit page and initialise session variables
st.set_page_config(page_title="PRIYA-SCOPE", layout="wide")

init_session()

# Store registration progress so it is not lost during Streamlit reruns
if "registration_step" not in st.session_state:
    st.session_state["registration_step"] = 1

if "registration_data" not in st.session_state:
    st.session_state["registration_data"] = {}

# Connect to the database and create the users table if needed
conn = connect_database()
create_user_table(conn)

# Check whether the COVID-19 records table exists and contains data
csv_path = Path(__file__).parent / "DATA" / "raw.csv"

cur = conn.cursor()
cur.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table' AND name='records'
""")

if cur.fetchone() is None or count_records(conn) == 0:
    load_csv(conn, csv_path)



# Display the main home page only when the user is logged in
if st.session_state["logged_in"]:
    
    st.subheader(f"Welcome, {st.session_state['username']}!")

    st.title("Global COVID-19 Overview")
    st.write("Explore COVID-19 statistics from around the world.")

    try:
        df = get_all_records(conn)

        # Filter out incomplete or invalid records before calculating statistics 
        country_data = df[
            (df["country"].notna()) &
            (df["continent"].notna()) &
            (df["population"] > 0)]
        
        # Calculate statistics
        total_cases = country_data["cases"].sum()
        total_deaths = country_data["deaths"].sum()
        total_countries = country_data["country"].nunique()

        # COVID-19 OVERVIEW STATISTICS
        st.markdown("### 🌍 Global Statistics")

        # Create three columns to display the global statistics side by side
        col1, col2, col3 = st.columns(3)

        with col1:
            with st.container(border=True):
                st.markdown("### 🦠")
                st.caption("TOTAL CASES IN THE WORLD")
                st.markdown(
                    f"<h2 style='color:#D62828;'>{total_cases:,}</h2>",
                    unsafe_allow_html=True)

        with col2:
            with st.container(border=True):
                st.markdown("### ⚕️")
                st.caption("TOTAL DEATHS IN THE WORLD")
                st.markdown(
                    f"<h2 style='color:#8B0000;'>{total_deaths:,}</h2>",
                    unsafe_allow_html=True)

        with col3:
            with st.container(border=True):
                st.markdown("### 🌎")
                st.caption("COUNTRIES REPRESENTED")
                st.markdown(
                    f"<h2 style='color:#D62828;'>{total_countries:,}</h2>",
                    unsafe_allow_html=True)


        fig = px.choropleth(
            df,
            locations="country",
            locationmode="country names",
            color="cases",
            hover_name="country",
            color_continuous_scale="Reds",
            title="COVID-19 Cases Around the World")

        st.plotly_chart(fig, use_container_width=True)
        
        # TOP 10 COUNTRIES BY COVID-19 CASES
        st.markdown("### 🏆 Top 10 Countries by Cases")

        top_10 = country_data.sort_values(
            by="cases",
            ascending=False).head(10)
        
        st.bar_chart(
            top_10,
            x="country",
            y="cases",
            horizontal=True,
            color="#D62828",
            sort="-cases",
            alt="Top 10 countries ranked by COVID-19 cases")
        
        # TOP 10 COUNTRIES BY COVID-19 DEATHS
        st.markdown("### ⚕️ Top 10 Countries by Deaths")

        top_10_deaths = country_data.sort_values(
            by="deaths",
            ascending=False).head(10)

        st.bar_chart(
            top_10_deaths,
            x="country",
            y="deaths",
            horizontal=True,
            color="#8B0000",
            sort="-deaths",
            alt="Top 10 countries ranked by COVID-19 deaths")
        

    except Exception as e:
        st.error(f"Could not load COVID-19 statistics: {e}")


else:
    # Display the application header and banner for users who are not logged in
    _, banner_col, _ = st.columns([1, 3, 1])

    with banner_col:
        st.image("assets/Banner.png", width=560)
        
    st.divider()
    
    # Create separate tabs for logging in and registering
    login_tab, register_tab = st.tabs(["Log in", "Register"])
    


    # LOGIN TAB
    with login_tab:
        
        # LOGIN CARD
        with st.container(border=True):

            st.subheader("Welcome Back!")
            st.write("Please enter your credentials to access PRIYA-SCOPE.")

            if st.session_state.pop("password_reset_success", False):
                st.success("Your password has been reset successfully. You can now log in.")

            # Collect the user's login details in a form
            with st.form("login_form"):
                username = st.text_input(
                    "Username",
                    placeholder="Enter your username")

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password")

                submitted = st.form_submit_button(
                    "Log in",
                    type="primary",
                    use_container_width=True)

        if st.button("Forgot Password?"):
            st.session_state["forgot_password_step"] = 1
            st.rerun()

        # Check whether the account exists before allowing password recovery
        if st.session_state.get("forgot_password_step") == 1:
            st.subheader("Reset Your Password")

            reset_username = st.text_input("Enter your username")

            if st.button("Continue", key="forgot_password_continue"):
                user = get_user(conn, reset_username.strip())

                if user is None:
                    st.error("No account found with that username.")

                else:
                    st.session_state["reset_username"] = reset_username.strip()
                    st.session_state["forgot_password_step"] = 2
                    st.rerun()
        
        # Allow the user to choose how they want to verify their identity        
        if st.session_state.get("forgot_password_step") == 2:
            st.subheader("Choose a Recovery Method")

            st.write("How would you like to recover your account?")

            if st.button("Verify using Email OTP"):
                st.session_state["forgot_password_step"] = 4
                st.rerun()

            if st.button("Answer my Security Question"):
                st.session_state["forgot_password_step"] = 3
                st.rerun()
        
        # Verify the user's identity using their saved security question
        if st.session_state.get("forgot_password_step") == 3:
            st.subheader("Verify Your Identity")

            username = st.session_state["reset_username"]
            user = get_user(conn, username)

            st.write("Your security question:")
            st.info(user[8])

            security_answer = st.text_input(
                "Enter your answer",
                type="password", placeholder='Enter your security answer')

            if st.button("Verify Answer"):
                if not security_answer.strip():
                    st.error("Please enter your security answer.")
                
                # Compare the entered answer with the stored hashed answer
                elif not is_valid_hash(security_answer.strip().casefold(), user[9]):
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
                    
                    # Generate and send an OTP then store it with its expiry time and attempt count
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

                # Allow the user to enter and verify the OTP sent to their recovery email
                entered_otp = st.text_input("Enter your 6-digit verification code", placeholder='Enter here')

                if st.button("Verify Code"):

                    if time.time() > st.session_state["reset_otp_expiry"]:
                        st.error("Your code has expired. Please request a new one.")

                    elif st.session_state["reset_otp_attempts"] >= 5:
                        st.error("Too many incorrect attempts. Please request a new code.")

                    else:
                        # If verification succeeds, move to password reset and clear the temporary OTP details
                        ok, message = verify_otp(
                            entered_otp,
                            st.session_state["reset_otp"],
                            st.session_state["reset_otp_expiry"])

                        if ok:
                            st.session_state["forgot_password_step"] = 5
                            st.session_state.pop("reset_otp", None)
                            st.session_state.pop("reset_otp_expiry", None)
                            st.session_state.pop("reset_otp_attempts", None)
                            st.rerun()

                        else:
                            # Generate and send a new OTP while resetting its expiry time and attempt counter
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
                        
        # Allow the user to enter and confirm their new password
        if st.session_state.get("forgot_password_step") == 5:

            st.subheader("Create a New Password")

            new_password = st.text_input(
                "Enter your new password",
                type="password", placeholder='Enter your new password')

            confirm_password = st.text_input(
                "Confirm your new password",
                type="password", placeholder='Enter your password again')

            if st.button("Reset Password"):

                # Validate the new password against the application's security requirements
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
                    # Update the user's password in the database after all validation checks pass
                    username = st.session_state["reset_username"]

                    update_password(conn, username, new_password)

                    st.session_state["password_reset_success"] = True

                    # Clear temporary recovery information and return the user to the login interface
                    st.session_state.pop("forgot_password_step", None)
                    st.session_state.pop("reset_username", None)
                    st.session_state.pop("reset_otp", None)
                    st.session_state.pop("reset_otp_expiry", None)
                    st.session_state.pop("reset_otp_attempts", None)

                    st.rerun()

        
        if submitted:
            ok, message = login_user(conn, username, password)

            if ok:
                # Retrieve the user's details and create their login session
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])
                st.rerun()
            else:
                st.error(message)
                
                
                
                
    # REGISTER TAB
    with register_tab:
        
        # REGISTRATION CARD
        with st.container(border=True):

            # STEP 1: PERSONAL DETAILS AND LOGIN CREDENTIALS
            if st.session_state["registration_step"] == 1:

                st.subheader("Personal Details and Login Credentials")
                st.write("Please enter your personal details and create your login credentials.")

                with st.form("registration_step_1"):

                    data = st.session_state["registration_data"]

                    first_name = st.text_input(
                        "First Name",
                        value=data.get("first_name", ""), placeholder='Enter your first name')

                    last_name = st.text_input(
                        "Last Name",
                        value=data.get("last_name", ""), placeholder='Enter your last name')

                    email = st.text_input(
                        "Email Address",
                        value=data.get("email", ""), placeholder='Enter your email address')

                    new_name = st.text_input(
                        "Choose a Username",
                        value=data.get("username", ""), placeholder='Enter your username')

                    new_password = st.text_input(
                        "Create Password - should contain uppercase, lowercase, number and symbol",
                        type="password", placeholder='Enter your password')

                    confirm = st.text_input(
                        "Confirm Password",
                        type="password", placeholder='Enter your password again')
                    
                    submitted = st.form_submit_button("Continue")

                if submitted:

                    if not all([
                        first_name.strip(),
                        last_name.strip(),
                        email.strip(),
                        new_name.strip(),
                        new_password,
                        confirm]): st.error("Please complete all fields.")
                    
                    elif get_user(conn, new_name.strip()) is not None:
                        st.error("This username is already taken. Please choose another.")

                    elif "@" not in email or "." not in email:
                        st.error("Please enter a valid email address.")

                    # Validate password strength and ensure both password entries match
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
                        # Save the registration details and proceed to email verification
                        st.session_state["registration_data"] = {
                            "first_name": first_name,
                            "last_name": last_name,
                            "email": email,
                            "username": new_name,
                            "password": new_password,
                            "email_verified": False}
                        
                        st.session_state["registration_step"] = 2
                        st.rerun()
            
            # STEP 2: EMAIL VERIFICATION
            elif st.session_state["registration_step"] == 2:

                st.subheader("Verify Your Email Address")

                # Retrieve the registration details and display the email awaiting verification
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
                            
                            # Generate and send an OTP to the registration email and store its expiry details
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

                    else:
                        # Enter and verify the code
                        entered_otp = st.text_input(
                            "Enter your 6-digit verification code", placeholder='Enter here')

                        if st.button("Verify Email"):
                            
                            # Check whether the verification code has expired or the attempt limit has been reached
                            if time.time() > st.session_state["otp_expiry"]:
                                st.error("Your code has expired. Please request a new one.")

                            elif st.session_state["otp_attempts"] >= 5:
                                st.error("Too many incorrect attempts. Please request a new code.")

                            else:
                                # Verify the entered OTP and update the registration status if successful
                                ok, message = verify_otp(
                                    entered_otp,
                                    st.session_state["email_otp"],
                                    st.session_state["otp_expiry"])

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
                    
                    # Allow the user to return to the previous registration step
                    if st.button("Back"):
                        st.session_state["registration_step"] = 1
                        st.rerun()

            # STEP 3: ACCOUNT RECOVERY
            elif st.session_state["registration_step"] == 3:

                st.subheader("Account Recovery")
                st.write("Set up your account recovery information.")

                # Retrieve the registration details for setting up account recovery
                data = st.session_state["registration_data"]

                # Allow the user to select their registration email or provide an alternative recovery email
                recovery_option = st.radio(
                    "Choose your recovery email option:",
                    ["Use my registration email", "Enter a different recovery email"],
                    key="recovery_option")

                if recovery_option == "Use my registration email":
                    recovery_email = data["email"]
                    st.info(f"Recovery email: {recovery_email}")

                else:
                    recovery_email = st.text_input(
                        "Enter your alternative recovery email",
                        key="recovery_email_input")

                with st.form("registration_step_2"):

                    # Collect a security question and answer for an alternative account recovery method
                    security_question = st.selectbox(
                        "Choose a security question",
                        [   "What is your favourite colour?",
                            "Who is your favourite cartoon character?",
                            "What was the name of your first pet?"      ])

                    security_answer = st.text_input(
                        "Your answer - (type in lowercase)",
                        type="password", placeholder='Enter your security answer').lower()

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
                        # Validate and save the account recovery details before proceeding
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
                
                # Display the saved registration and account recovery details for the user to review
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
                # Allow the user to return to account recovery or proceed to the final review
                with col1:
                    if st.button("Back"):
                        st.session_state["registration_step"] = 3
                        st.rerun()

                with col2:
                    if st.button("Continue", key="review_details_continue"):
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
                        
                        # Ensure the user has accepted the terms and verified their email before account creation
                        if not accepted:
                            st.error("You must accept the Terms and Conditions.")

                        elif not data.get("email_verified", False):
                            st.error("Please verify your email before creating an account.")

                        else:
                            # Create the user account by saving the validated registration details in the database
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
                                True)

                            if ok:
                                user = get_user(conn, data["username"])
                                log_in(user[1], user[3])

                                st.success("Registration successful! Your account has been created.")
                                
                                # Reset the registration process and clear the saved registration details
                                st.session_state["registration_step"] = 1
                                st.session_state["registration_data"] = {}

                                # Remove temporary account recovery information
                                st.session_state.pop("recovery_option", None)
                                st.session_state.pop("recovery_email_input", None)

                                # Refresh the application to display the logged-in home page
                                st.rerun()

                            else:
                                # Display an error if account creation fails
                                st.error(message)


conn.close()
