
class CovidAnalytics:

    def __init__(self, df):
        # Store a copy of the COVID-19 dataset.
        self.df = df.copy()

    def get_countries(self):
        # Return a sorted list of available countries.
        return sorted(self.df["country"].dropna().unique())

    def get_country_details(self, country):
        # Retrieve the selected country's records.
        country_data = self.df[self.df["country"] == country]

        if country_data.empty:
            return None

        population = country_data["population"].sum()
        cases = country_data["cases"].sum()
        deaths = country_data["deaths"].sum()

        # Calculate the death rate as a percentage of reported cases.
        death_rate = (deaths / cases * 100) if cases > 0 else 0

        return {
            "population": population,
            "cases": cases,
            "deaths": deaths,
            "death_rate": death_rate
        }
