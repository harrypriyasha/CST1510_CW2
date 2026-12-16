from pathlib import Path

import pandas as pd
import requests

    # ---- Settings: the only part you change for your own data ----------------
URL = "https://disease.sh/v3/covid-19/countries"
PARAMS = {}
RECORDS_KEY = None                # the key that holds the list of records (None if the reply is already a list)


RENAME = {}                       # ugly column name -> short column name
KEEP = ["country", "continent", "cases", "deaths", "population"]                       # the columns you want, e.g. ["country", "continent", "cases"]
MUST_HAVE = ["cases", "continent"]                   # drop any row that is empty in these columns

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"

# Define a class to handle retrieving, processing and saving COVID-19 data.
class DataLoader:

    def __init__(self, url, params, records_key=None):
        """Initialise the DataLoader with API settings and empty data attributes."""
        self.url = url
        self.params = params
        self.records_key = records_key

        self.data = None
        self.df = None
        
        
    def get_data(self):
        """Retrieve COVID-19 data from the API."""
        try:
            response = requests.get(
                self.url,
                params=self.params,
                timeout=15)
            response.raise_for_status()

            self.data = response.json()
            return self.data

        except requests.RequestException as error:
            print("Could not get the data:", error)
            return None
        
        
        
    def make_table(self):
        """Convert the API data into a pandas DataFrame."""
        if self.data is None:
            print("No data available to convert.")
            return None

        records = self.data[self.records_key] if self.records_key else self.data
        self.df = pd.json_normalize(records, sep="_")

        return self.df

    
    def tidy_data(self):
        """Rename, select and clean the DataFrame."""
        if self.df is None:
            print("No DataFrame available to clean.")
            return None

        self.df = self.df.rename(columns=RENAME)
        self.df = self.df[KEEP]
        self.df = self.df.dropna(subset=MUST_HAVE)

        return self.df


    def save_data(self, path):
        """Save the cleaned DataFrame as a CSV file."""
        if self.df is None:
            print("No DataFrame available to save.")
            return

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        self.df.to_csv(path, index=False)

        print(f"Saved {len(self.df)} rows to {path}")


if __name__ == "__main__":

    # Create a DataLoader object
    loader = DataLoader(URL, PARAMS, RECORDS_KEY)

    # Retrieve COVID-19 data
    data = loader.get_data()

    if data is not None:

        # Convert the data into a DataFrame
        table = loader.make_table()

        # Clean the DataFrame
        table = loader.tidy_data()

        # Display the first five rows
        print(table.head())

        # Save the cleaned data
        loader.save_data(RAW_FILE)
