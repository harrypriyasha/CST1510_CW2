
class CovidAnalytics:

    def __init__(self, df):
        """Initialise the class with a copy of the COVID-19 dataset."""
        self.df = df.copy()

    def get_countries(self):
        """Return a sorted list of unique countries in the dataset."""
        return sorted(self.df["country"].dropna().unique())

    def get_country_details(self, country):
        """Calculate and return population, cases, deaths and death rate for a selected country.
        Return None if the selected country is not found.
        """

        # Checks which rows match the selected country
        country_data = self.df[self.df["country"] == country]

        if country_data.empty:
            return None

        population = country_data["population"].sum()
        cases = country_data["cases"].sum()
        deaths = country_data["deaths"].sum()

        # Calculate the death rate as a percentage of reported cases.
        death_rate = (deaths / cases * 100) if cases > 0 else 0

        return {    "population": population,
                    "cases": cases,
                    "deaths": deaths,
                    "death_rate": death_rate}
