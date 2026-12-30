"""Send warnings and errors to Home Assistant.

They are received by the automation "App Log - Warning" in homeassistant-config,
which also holds back repeats. The address contains a secret webhook id, so it
comes from the environment variable HA_LOG_URL. Without it nothing is sent.

The same file is used in the tv and flash repos.
"""
import logging
import os
import sys

import requests


class HomeAssistantHandler(logging.Handler):
    def __init__(self, source, url=None):
        super().__init__(logging.WARNING)
        self.source = source
        self.url = url or os.environ.get('HA_LOG_URL')

    def emit(self, record):
        if not self.url:
            return
        try:
            requests.post(self.url, timeout=5, data={
                'source': self.source,
                'levelname': record.levelname,
                'msg': record.getMessage(),
            })
        except Exception as err:
            # Logging must never stop the program. Print only the type, as the
            # error text contains the secret address.
            print("Could not log to Home Assistant: {}".format(type(err).__name__), file=sys.stderr)
