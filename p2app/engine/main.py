# p2app/engine/main.py
#
# ICS 33 Winter 2026
# Project 2: Learning to Fly
#
# An object that represents the engine of the application.
#
# This is the outermost layer of the part of the program that you'll need to build,
# which means that YOU WILL DEFINITELY NEED TO MAKE CHANGES TO THIS FILE.

import sqlite3
from p2app.events import *


class Engine:
    """An object that represents the application's engine, whose main role is to
    process events sent to it by the user interface, then generate events that are
    sent back to the user interface in response, allowing the user interface to be
    unaware of any details of how the engine is implemented.
    """

    def __init__(self):
        """Initializes the engine"""
        self._connection = None


    def process_event(self, event):
        """A generator function that processes one event sent from the user interface,
        yielding zero or more events in response."""

        # This is a way to write a generator function that always yields zero values.
        # You'll want to remove this and replace it with your own code, once you start
        # writing your engine, but this at least allows the program to run.
        if isinstance(event, QuitInitiatedEvent):
            yield from self._quit()

        elif isinstance(event, OpenDatabaseEvent):
            yield from self._open_database(event)

        elif isinstance(event, CloseDatabaseEvent):
            yield from self._close_database()

        elif isinstance(event, StartContinentSearchEvent):
            yield from self._search_continent(event)

        elif isinstance(event, LoadContinentEvent):
            yield from self._load_continent(event)

        elif isinstance(event, SaveNewContinentEvent):
            yield from self._save_new_continent(event)

        elif isinstance(event, SaveContinentEvent):
            yield from self._save_continent(event)

        elif isinstance(event, StartCountrySearchEvent):
            yield from self._country_search(event)

        elif isinstance(event, LoadCountryEvent):
            yield from self._load_country(event)

        elif isinstance(event, SaveNewCountryEvent):
            yield from self._save_new_country(event)

        elif isinstance(event, SaveCountryEvent):
            yield from self._save_country(event)

        elif isinstance(event, StartRegionSearchEvent):
            yield from self._search_region(event)

        elif isinstance(event, LoadRegionEvent):
            yield from self._load_region(event)

        elif isinstance(event, SaveNewRegionEvent):
            yield from self._save_new_region(event)

        elif isinstance(event, SaveRegionEvent):
            yield from self._save_region(event)

    def _quit(self):
        if self._connection:
            self._connection.close()
            self._connection = None
        yield EndApplicationEvent()

    def _open_database(self, event):
        try:
            path = event.path()
            self._connection = sqlite3.connect(path)
            self._connection.execute("PRAGMA foreign_key = ON;")\
            yield DatabaseOpenedEvent(path)

        except Exception as e:
            yield DatabaseOpenFailedEvent(f"Failed to open database due to error {str(e)}")

    def _close_database(self):
        if self._connection:
            self._connection.close()
            self._connection = None
        yield DatabaseClosedEvent()

    def _search_continent(self, event):
        code = event._continent_code()
        name = event.name()

        query = "SELECT continent_id, continent_code, name FROM continent WHERE TRUE"
        params = []

        if code:
            query += " AND continent_code = ?"
            params.append(code)

        if name:
            query += " AND name = ?"

        cursor = self._connection.execute(query, params)

        for row in cursor:
            continent = Continent(continent_id = row[0],
                                  continent_code = row[1],
                                  name = row[2])
            yield ContinentSearchResultEvent(continent)

    def _load_continent(self, event):
        continent_id = event.continent_id()
        query = "SELECT continent_id, continent_code, name FROM continent WHERE continent_id = ?"
        cursor = self._connection.execute(query, (continent_id))

        row = None
        for r in cursor:
            row = r
            break

        if row:
            continent = Continent(continent_id = row[0],
                                  continent_code = row[1],
                                  name = row[2])
            yield ContinentLoadedEvent(continent)

    def _save_new_continent(self, event):
        try:
            continent = event.continent()

            query = "INSERT INTO continent (continent_code, name) VALUES (?, ?)"
            self._connection.execute(query, (continent.continent_code, continent.name))

            self._connection.commit()

            cursor = self._connection.execute("SELECT MAX(continent_id) FROM continent")

            new_id = None
            for r in cursor:
                new_id = r[0]
                break

            cursor = self._connection.execute(
                "SELECT continent_id, continent_code, name FROM continent "
                "WHERE continent_id = ?", (new_id,))

            row = None
            for r in cursor:
                row = r
                break

            if row:
                save_continent = Continent(continent_id = row[0],
                                           continent_code = row[1],
                                           name = row[2])
                yield ContinentLoadedEvent(save_continent)

            else:
                yield SaveContinentFailedEvent("Failed to access saved continent")

        except Exception as e:
            yield SaveContinentFailedEvent(f"Failed to save continent due to {str(e)}")

        def _save_continent(self, event):
            try:
                continent = event.continent()
                self._connection.execute("UPDATE continent SET continent_code = ? , name = ? "
                                         "WHERE continent_id = ?",
                                         (continent.continent_code, continent.name,
                                          continent.continent_id))
                self._connection.commit()

                yield ContinentSavedEvent(continent)

            except Exception as e:
                yield SaveContinentFailedEvent(f"Failed to update continent dur to {str(e)}")

        def _country_search(self, event):
            code = event.country_code()
            name = event.name()

            query = ("SELECT country_id, country_code, name, continent_id, "
                     "wikipedia_link, keywords FROM country WHERE TRUE")
            params = []

            if code:
                query += " AND country_code = ?"
                params.append(code)

            if name:
                query += " AND name = ?"
                params.append(name)

            cursor = self._connection.execute(query, params)

            for r in cursor:
                country = Country(country_id = r[0],
                                  country_code = r[1],
                                  name = r[2],
                                  continent_id = r[3],
                                  wikipedia_link = r[4],
                                  keywords = r[5])
                yield CountrySearchResultEvent(country)

        def _load_country(self, event):
            country_id = event.country_id()

            query = ("SELECT country_id, country_code, name, continent_id, "
                     "wikipedia_link, keywords FROM country WHERE country_id = ?")
            cursor = self._connection.execute(query, (country_id,))

            row = None
            for r in cursor:
                row = r
                break

            if row:
                country = Country(country_id = row[0],
                                  country_code = row[1],
                                  name = row[2],
                                  continent_id = row[3],
                                  wikipedia_link = row[4],
                                  keywords = row[5])
                yield CountryLoadedEvent(country)

        def _save_new_country(self, event):
            try:
                country = event.country()

                keywords = country.keywords if country.keywords else None

                query = (
                    "INSERT INTO country (country_code, name, continent_id, wikipedia_link, keywords) "
                    "VALUES (?, ?, ?, ?, ?)")
                self._connection.execute(query,
                                         (country.country_code, country.name, country.continent_id,
                                          country.wikipedia_link, keywords))

                self._connection.commit()

                cursor = self._connection.execute("SELECT MAX(country_id) FROM country")

                new_id = None
                for r in cursor:
                    new_id = r[0]
                    break

                cursor = self._connection.execute("SELECT country_id, country_code, name,"
                                                  "continent_id, wikipedia_link, keywords FROM country "
                                                  "WHERE country_id = ?", (new_id,))

                row = None
                for r in cursor:
                    row = r
                    break

                if row:
                    saved_country = Country(country_id = row[0],
                                            country_code = row[1],
                                            name = row[2],
                                            continent_id = row[3],
                                            wikipedia_link = row[4],
                                            keywords = row[5])
                    yield CountrySavedEvent(saved_country)

                else:
                    yield SaveCountryFailedEvent("Failed to access saved country")

            except Exception as e:
                yield SaveCountryFailedEvent(f"Failed to save country due to {str(e)}")

        def _save_country(self, event):
            try:
                country = event.country()
                keywords = country.keywords if country.keywords else None

                query = (
                    "UPDATE country SET country_code = ?, name = ?, continent_id = ?, wikipedia_link = ?,"
                    " keywords = ? WHERE country_id = ?")

                self._connection.execute(query, (country.country_code, country.name,
                                                 country.continent_id, country.wikipedia_link,
                                                 keywords, country.country_id))

                self._connection.commit()

                yield CountrySavedEvent(country)

            except Exception as e:
                yield SaveCountryFailedEvent(f"Failed to update country due to {str(e)}")

        def _search_region(self, event):
            region_code = event.region_code()
            local_code = event.local_code()
            name = event.name()

            query = ("SELECT region_id, region_code, local_code, name, continent_id, "
                     "country_id, wikipedia_link, keywords FROM region WHERE TRUE")
            params = []

            if region_code:
                query += " AND region_code = ?"
                params.append(region_code)

            if local_code:
                query += " AND local_code = ?"
                params.append(local_code)

            if name:
                query += " AND name = ?"
                params.append(name)

            cursor = self._connection.execute(query, params)

            for row in cursor:
                region = Region(region_id = row[0],
                                region_code = row[1],
                                local_code = row[2],
                                name = row[3],
                                continent_id = row[4],
                                country_id = row[5],
                                wikipedia_link = row[6],
                                keywords = row[7]
                                )
                yield RegionSearchResultEvent(region)

        def _load_region(self, event):
            region_id = event.region_id()

            query = ("SELECT region_id, region_code, local_code, name, continent_id, "
                     "country_id, wikipedia_link, keywords FROM region WHERE region_id = ?")
            cursor = self._connection.execute(query, (region_id,))

            row = None
            for r in cursor:
                row = r
                break

            if row:
                region = Region(region_id = row[0],
                                region_code = row[1],
                                local_code = row[2],
                                name = row[3],
                                continent_id = row[4],
                                country_id = row[5],
                                wikipedia_link = row[6],
                                keywords = row[7]
                                )
                yield RegionLoadedEvent(region)

        def _save_new_region(self, event):
            try:
                region = event.region()

                wikipedia_link = region.wikipedia_link if region.wikipedia_link else None
                keywords = region.keywords if region.keywords else None

                query = ("INSERT INTO region (region_code, local_code, name, "
                         "continent_id, country_id, wikipedia_link, keywords) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?)")
                self._connection.execute(query, (region.region_code, region.local_code,
                                                 region.name, region.continent_id,
                                                 region.country_id,
                                                 wikipedia_link, keywords))

                self._connection.commit()

                cursor = self._connection.execute("SELECT MAX(region_id) FROM region")

                new_id = None
                for r in cursor:
                    new_id = r[0]
                    break

                cursor = self._connection.execute("SELECT region_id, region_code, local_code, "
                                                  "name, continent_id, country_id, wikipedia_link, keywords FROM region "
                                                  "WHERE region_id = ?", (new_id,))

                row = None
                for r in cursor:
                    row = r
                    break

                if row:
                    saved_region = Region(region_id = row[0],
                                          region_code = row[1],
                                          local_code = row[2],
                                          name = row[3],
                                          continent_id = row[4],
                                          country_id = row[5],
                                          wikipedia_link = row[6],
                                          keywords = row[7]
                                          )
                    yield RegionSavedEvent(saved_region)

                else:
                    yield SaveRegionFailedEvent("Failed to access saved region")

            except Exception as e:
                yield SaveRegionFailedEvent(f"Failed to save region due to {str(e)}")

        def _save_region(self, event):
            try:
                region = event.region()
                keywords = region.keywords if region.keywords else None
                wikipedia_link = region.wikipedia_link if region.wikipedia_link else None

                query = ("UPDATE region SET region_code = ?, local_code = ?, name = ?, "
                         "continent_id = ?, country_id = ?, wikipedia_link = ?,"
                         " keywords = ? WHERE region_id = ?")

                self._connection.execute(query, (region.region_code, region.local_code,
                                                 region.name, region.continent_id,
                                                 region.country_id,
                                                 wikipedia_link, keywords, region.region_id))

                self._connection.commit()

                yield RegionSavedEvent(region)

            except Exception as e:
                yield SaveRegionFailedEvent(f"Failed to update region due to {str(e)}")