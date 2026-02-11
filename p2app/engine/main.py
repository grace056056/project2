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
