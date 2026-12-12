# PRIYA-SCOPE

PRIYA-SCOPE is a COVID-19 Data and Analytics Platform designed for students, researchers, healthcare professionals and medical staff who want to explore and understand COVID-19 trends across different countries.It provides interactive dashboards, data tables and AI-powered insights to help users analyse COVID-19 statistics and better understand the impact of the pandemic.

**Data source:** [disease.sh COVID-19 API](https://disease.sh/v3/covid-19/countries)

The application retrieves country-level COVID-19 data, including country, continent, total cases, deaths and population.

## Live Demo

Try PRIYA-SCOPE here: [Launch PRIYA-SCOPE](https://priya-scope.streamlit.app/)

## Run it

1. Clone or download the repository.
2. Open the project folder in your terminal.
3. Install the required packages:

```bash
python -m pip install -r requirements.txt
```

4. Retrieve the latest COVID-19 data from the API:

```bash
python fetch_data.py
```

5. Load the data into the database:

```bash
python load_data.py
```

6. Start the Streamlit application:

```bash
streamlit run Home.py
```

## AI configuration

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your API key.

**Important:** Never upload `secrets.toml` to GitHub because it contains private information.

## What is in it

| File or folder | Job |
|---|---|
| `Home.py` | Main entry point of the Streamlit application |
| `pages/1_Data.py` | Displays COVID-19 data |
| `pages/2_Dashboard.py` | Displays interactive charts and COVID-19 analytics |
| `pages/3_Manage.py` | Allows users to add, edit and delete records |
| `pages/4_Ask_AI.py` | Allows users to ask AI-powered questions about the data |
| `pages/5_Profile.py` | Allows users to view and manage their profile |
| `app_model/` | Contains the supporting code for the database, users, login sessions, email verification, AI and COVID-19 analytics |
| `fetch_data.py` | Retrieves COVID-19 data from the API, cleans it and saves it as a CSV file |
| `load_data.py` | Creates database tables, loads COVID-19 records and migrates existing users from `users.txt` if required |
| `DATA/` | Stores the raw CSV file and local SQLite database |
| `assets/` | Stores application images and design assets |
| `.streamlit/` | Contains Streamlit configuration and example secrets |
| `tests/` | Contains automated tests for the application |
| `requirements.txt` | Lists the Python packages required to run the application |

## Running the tests

To run the automated tests, use:

```bash
python -m pytest -v
```

The tests cover important application features, including user registration and login, password security, record management, data searching and AI functionality.

## Database note

The application uses a local SQLite database stored in `DATA/app.db`. The database file is not included in the GitHub repository. When setting up the application for the first time, run `fetch_data.py` and `load_data.py` to retrieve the data and initialise the database. A fresh or deployed installation may require users to register a new account.
























## What is in it

| File | Job |
|---|---|
| `fetch_data.py` | gets the data from the API |
| `load_data.py` | copies it into the database |
| `main.py`, `pages/` | the Streamlit app |
| `app_model/` | the code: database, users, data, login state, AI |
````

**Final test.** Using a brand-new account, tick off each of these:

- [ ] Delete `DATA/app.db`, run `python load_data.py`, start the app
- [ ] Register a new user and log in
- [ ] Data page: search and sort work
- [ ] Dashboard: the filters change the charts
- [ ] Manage page: add, edit and delete a row
- [ ] Ask AI: gives an answer (or shows the key instructions)
- [ ] `python -m pytest` is all green (if you did Step 6)
- [ ] `git status` shows no `.db`, `users.txt` or `secrets.toml`

> **Optional:** Streamlit Community Cloud can put your app online. Your database is not in GitHub, so a hosted copy starts empty.
> Read topic `04` before you try. Running it on your own computer is enough.
