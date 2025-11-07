import atexit
import brainflow
import curses
import numpy

from . import packetlosstracker

class Display:
    last_packet_count = 0
    concentration = None
    relaxation = None

    def __init__(self, board_id, predict=False):
        reference_package_nums = []
        # cyton daisy is 0, 2, 4, 8...
        if board_id == brainflow.BoardIds.CYTON_DAISY_BOARD.value:
            for i in range(0,255,2):
                reference_package_nums.append(i)
        # almost everything else is 0, 1, 2, 3..
        else:
            for i in range(0,255):
                reference_package_nums.append(i)

        self.packet_loss_tracker = packetlosstracker.PacketLossTracker(reference_package_nums)
        self.package_num_channel = brainflow.BoardShim.get_package_num_channel(board_id)
        self.sample_rate = brainflow.BoardShim.get_sampling_rate(board_id)

        channels = brainflow.BoardShim.get_eeg_channels(board_id)
        names = brainflow.BoardShim.get_eeg_names(board_id)
        self.eeg_channels = {channels[i]: names[i] for i in range(len(channels))}

        if predict:
            brainflow.MLModel.disable_ml_logger()

            # Initiate concentration
            concentration_params = brainflow.BrainFlowModelParams(brainflow.BrainFlowMetrics.CONCENTRATION.value,
                                                                  brainflow.BrainFlowClassifiers.KNN.value)
            self.concentration = brainflow.MLModel(concentration_params)
            self.concentration.prepare()

            # Initiate relaxation
            relaxation_params = brainflow.BrainFlowModelParams(brainflow.BrainFlowMetrics.RELAXATION.value,
                                                               brainflow.BrainFlowClassifiers.REGRESSION.value)
            self.relaxation = brainflow.MLModel(relaxation_params)
            self.relaxation.prepare()

        self.stdscr = curses.initscr()
        atexit.register(self.reset)

    def callback(self, data, data_transposed, data_buffer, data_buffer_transposed):

        self.packet_loss_tracker.add_samples(data[self.package_num_channel])

        if self.packet_loss_tracker.packets_received - self.last_packet_count < self.sample_rate:
            return

        self.last_packet_count = self.packet_loss_tracker.packets_received

        line = 0

        self.stdscr.addstr(line, 0, " Samples: {:>15n}".format(self.packet_loss_tracker.packets_received))
        self.stdscr.addstr(line, 28, "    Loss: {:>15n}".format(self.packet_loss_tracker.packets_lost))
        line += 1
        self.stdscr.addstr(line, 0, "  Buffer: {:>15n}".format(len(data_buffer_transposed)))
        self.stdscr.addstr(line, 28, "    Rate: {:>15n}".format(self.sample_rate))
        line += 2

        for channel, name in self.eeg_channels.items():
            channel_average = numpy.average(numpy.absolute(data_buffer[channel][-3*self.sample_rate:]))
            if channel % 2:
                self.stdscr.addstr(line, 0, "{:>4}({:>2n}): {:>15n}".format(name, channel, round(channel_average)))
            else:
                self.stdscr.addstr(line, 28, "{:>4}({:>2n}): {:>15n}".format(name, channel, round(channel_average)))
                line += 1

        if self.concentration is not None and len(data_buffer_transposed) >= 3 * self.sample_rate:
            line += 1
            # Calculate feature_vector
            bands = brainflow.DataFilter.get_avg_band_powers(data=numpy.asarray(data_buffer), channels=list(self.eeg_channels.keys()),
                                                             sampling_rate=int(self.sample_rate), apply_filter=True)
            feature_vector = numpy.concatenate((bands[0], bands[1]))

            self.stdscr.addstr(line, 0, "   Focus: {:>15}".format("{:%}".format(self.concentration.predict(feature_vector))))
            self.stdscr.addstr(line, 28, "   Relax: {:>15}".format("{:%}".format(self.relaxation.predict(feature_vector))))
            line += 1

        self.stdscr.refresh()

    def reset(self):
        curses.endwin()
