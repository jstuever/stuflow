import atexit
import brainflow
import numpy
import time

class Board(brainflow.BoardShim):
    streaming = False
    data_buffer = []
    data_buffer_size = 128

    def __init__(self, board_id, input_params: brainflow.BrainFlowInputParams):
        super().__init__(board_id, input_params)
        if board_id == brainflow.BoardIds.STREAMING_BOARD.value:
            sample_rate = brainflow.BoardShim.get_sampling_rate(int(input_params.other_info))
        elif board_id == brainflow.BoardIds.PLAYBACK_FILE_BOARD.value:
            sample_rate = brainflow.BoardShim.get_sampling_rate(int(input_params.other_info))
        else:
            sample_rate = brainflow.BoardShim.get_sampling_rate(board_id)
        self.data_buffer_size = sample_rate * 10
        self.prepare_session()
        atexit.register(self.stop)

    def start(self, callback, streamer_params=None):
        if not isinstance(callback, list):
            callback = [callback]

        if not self.streaming:
            self.log_message(brainflow.board_shim.LogLevels.LEVEL_INFO.value, "Starting brainflow board input streaming")
            self.start_stream(streamer_params=streamer_params)
            self.streaming = True
            time.sleep(1)

        while self.streaming:
            time.sleep(.001)
            data = self.get_board_data()
            if len(data) == 0:
                continue

            data_transposed = numpy.transpose(data)

            for row in data_transposed:
                self.data_buffer.append(row)

            if len(self.data_buffer) > self.data_buffer_size:
                self.data_buffer = self.data_buffer[-self.data_buffer_size:]

            for call in callback:
                call(data, data_transposed, numpy.transpose(self.data_buffer), self.data_buffer)

    def stop(self):
        if not self.streaming:
            return
        self.log_message(brainflow.board_shim.LogLevels.LEVEL_INFO.value, "Stopping brainflow board input streaming")
        self.streaming = False
        self.stop_stream()
        self.release_session()
