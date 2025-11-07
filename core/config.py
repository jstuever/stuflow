import configparser
import os

class Config():
    config = configparser.ConfigParser()

    def __init__(self):
        self.filename = os.path.expanduser("~/.config/stuflow.conf")
        self.load()

    def get(self, section, value, default=""):
        if not self.config.has_section(section):
            return fallback
        return self.config[section].get(value, default)

    def load(self):
        if os.path.isfile(self.filename):
            self.config.read(self.filename)

    def save(self):
        with open(self.filename, 'w') as configfile:
            self.config.write(configfile)
