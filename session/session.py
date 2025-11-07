import brainflow
import numpy
import time

from core import Config
from core import Store

class Session:
    config = Config()
    first = True
    metadata = {}
    sample_rate = 0
    session_directory = ""
    session_name = ""
    session_type = "None"

    def __init__(self, board_id):
        self.timestamp_channel = brainflow.BoardShim.get_timestamp_channel(board_id)
        self.sample_rate = brainflow.BoardShim.get_sampling_rate(board_id)
        self.session_name = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
        self.session_directory = "data/session/" + self.session_name + "/"
        self.data_file = Store(self.session_directory + self.session_name + "-samples.csv.gz")
        self.event_file = Store(self.session_directory + self.session_name + "-events.csv.gz")
        self.metadata_file = Store(self.session_directory + self.session_name + "-metadata.json")

        self.metadata['brainflow_board_id'] = board_id
        self.metadata['session_name'] = self.session_name
        self.metadata['session_type'] = self.session_type
        self.metadata_file.to_json(self.metadata)

    def callback(self, data, data_transposed, data_buffer, data_buffer_transposed):
        self.data_file.callback(data, data_transposed, data_buffer, data_buffer_transposed)
        if len(data_transposed) > 0:
            self.last_timestamp = data_transposed[len(data_transposed)-1][self.timestamp_channel]
            if self.first:
                self.write_event("", "Session Initiated")
                self.first = False

    def input(self, message, key, section="SESSION_DEFAULTS"):
        default = self.config.get(section, key, "")
        result = input(message + " [" + default + "]: ")
        if result == "":
            result = default
        return result

    def write_event(self, mark, comment=""):
        self.event_file.to_csv([[ self.last_timestamp, mark, comment ]])
