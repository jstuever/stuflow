import atexit
import curses
import datetime
import json
import math
import random
import string
import time

from . import session

class TextSession(session.Session):
    labels = []
    max_label_len= 0
    current_label_index = 0

    session_type = "text"
    session_duration = 0 #seconds
    event_duration = 2 #seconds

    def __init__(self, board_id):

        random.seed()

        self.metadata['subject'] = self.input("Enter subject's name", "subject_name")
        print("Using subject: " + self.metadata['subject'])

        self.metadata['comments'] = self.input("Enter comments", "comments")
        print("Using comments: " + self.metadata['comments'])

        while len(self.labels) == 0:
            for label in self.input("Enter a comma seperated list of text labels to train", "labels").split(","):
                if label != '':
                    label = label.strip()
                    self.labels.append(label)
                    self.max_label_len = max(self.max_label_len, len(label))
        self.labels.sort()
        self.metadata['labels'] = json.dumps(self.labels)
        print("Using labels: " + str(self.labels))

        while self.session_duration == 0:
            value = self.input("How many minutes should this session operate?", "session_duration")
            if value.isdigit():
                self.session_duration = 60 * int(value)
        self.metadata['session_duration'] = self.session_duration
        print("Using session duration: " + str(self.session_duration))

        self.metadata['event_duration'] = self.event_duration
        print("Using event duration: " + str(self.event_duration))

        self.session_start = datetime.datetime.now()
        self.current_event_start = self.session_start

        super().__init__(board_id)
        self.stdscr = curses.initscr()
        curses.curs_set(0)
        atexit.register(self.reset)

    def callback(self, data, data_transposed, data_buffer, data_buffer_transposed):
        super().callback(data, data_transposed, data_buffer, data_buffer_transposed)

        # Exit when session_duration is zero.
        if self.session_duration == 0:
            exit()

        # Do nothing until the current event duration expires
        delta = datetime.datetime.now() - self.current_event_start
        if delta.total_seconds() <= self.event_duration:
            return

        # Exit when the session expires
        delta = datetime.datetime.now() - self.session_start
        if delta.total_seconds() > self.session_duration:
            label = "Session has ended after " + str(round(delta.total_seconds()/60)) + " minute(s)."
            # Zero session_duration to write remaining samples to disk and exit on next callback.
            self.session_duration = 0
            self.write_event("", label)
        else:
            # Ensure we always show a different label
            last_label_index= self.current_label_index
            while self.current_label_index == last_label_index:
                self.current_label_index = random.randrange(len(self.labels))
            label = self.labels[self.current_label_index]
            self.write_event(label, "Displayed text label centered on screen")

        self.stdscr.clear()
        height, width = self.stdscr.getmaxyx()
        self.stdscr.addstr( math.floor(height/2), math.floor((width-len(label))/2), "{}".format(label))
        self.stdscr.refresh()

        self.current_event_start = datetime.datetime.now()

        # Exiting; sleep 5 seconds to capture latent samples
        if self.session_duration == 0:
            time.sleep(5)

    def reset(self):
        curses.curs_set(1)
        curses.endwin()
