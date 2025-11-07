#!/usr/bin/env python3
import argparse
import matplotlib.pyplot as plt
import numpy
import brainflow
import json
import os
import pandas

class Loader:
    metadata = {}

    def filter_bandpass(self, data, low, high, filter_type=brainflow.data_filter.FilterTypes.BESSEL.value, order=4, ripple=0):
        eeg_channels = brainflow.board_shim.BoardShim.get_eeg_channels(self.board_id)
        sampling_rate=brainflow.board_shim.BoardShim.get_sampling_rate(self.board_id)
        data = numpy.transpose(data)
        band_width = high - low
        center_freq = low + (band_width)/2
        for channel in eeg_channels:
            channel_data = numpy.array(data[channel])
            brainflow.data_filter.DataFilter.perform_bandpass( channel_data, sampling_rate=sampling_rate,
                    center_freq=center_freq, band_width=band_width, order=order, filter_type=filter_type, ripple=ripple)
            data[channel] = pandas.Series(channel_data)
        return numpy.transpose(data)

    def filter_highpass(self, data, cutoff, filter_type=brainflow.data_filter.FilterTypes.BESSEL.value, order=4, ripple=0):
        eeg_channels = brainflow.board_shim.BoardShim.get_eeg_channels(self.board_id)
        sampling_rate=brainflow.board_shim.BoardShim.get_sampling_rate(self.board_id)
        data = numpy.transpose(data)
        for channel in eeg_channels:
            channel_data = numpy.array(data[channel])
            brainflow.data_filter.DataFilter.perform_highpass( channel_data, sampling_rate=sampling_rate,
                    cutoff=cutoff, order=order, filter_type=filter_type, ripple=ripple)
            data[channel] = pandas.Series(channel_data)
        return numpy.transpose(data)

    def filter_lowpass(self, data, cutoff, filter_type=brainflow.data_filter.FilterTypes.BESSEL.value, order=4, ripple=0):
        eeg_channels = brainflow.board_shim.BoardShim.get_eeg_channels(self.board_id)
        sampling_rate=brainflow.board_shim.BoardShim.get_sampling_rate(self.board_id)
        data = numpy.transpose(data)
        for channel in eeg_channels:
            channel_data = numpy.array(data[channel])
            brainflow.data_filter.DataFilter.perform_lowpass( channel_data, sampling_rate=sampling_rate,
                    cutoff=cutoff, order=order, filter_type=filter_type, ripple=ripple)
            data[channel] = pandas.Series(channel_data)
        return numpy.transpose(data)

    def filter_rolling(self, data, period=1, operation=brainflow.data_filter.AggOperations.MEAN.value):
        eeg_channels = brainflow.board_shim.BoardShim.get_eeg_channels(self.board_id)
        data = numpy.transpose(data)
        for channel in eeg_channels:
            channel_data = numpy.array(data[channel])
            brainflow.data_filter.DataFilter.perform_rolling_filter(data=channel_data, period=period, operation=operation)
            data[channel] = pandas.Series(channel_data)
        return numpy.transpose(data)

    def get_events(self, channels=['eeg'], labels=[]):
        selected_channels = []
        for channel in channels:
            if channel == 'eeg':
                selected_channels.extend(brainflow.board_shim.BoardShim.get_eeg_channels(self.board_id))
            else:
                print("ERROR: unable to select brainflow channel: " + str(channel))
        selected_channels.sort()
        #selected_channels.insert(0,self.timestamp_channel)
        return self.events.take(selected_channels, axis=2)

    def get_labels(self):
        return self.labels

    def load(self, metadata_file, refresh_cache=True):
        print("Loading session: " + metadata_file)
        error = self.load_metadata(metadata_file)
        if error is not None:
            return(error)

        self.board_id = self.metadata.get("brainflow_board_id")
        print("board_id: " + str(self.board_id))
        if self.board_id is None:
            return("FATAL: brainflow_board_id undefined in metadata")

        self.name = self.metadata.get("session_name")
        if self.name is None:
            return("FATAL: name undefined in metadata")

        self.path = os.path.dirname(metadata_file)
        self.timestamp_channel = brainflow.board_shim.BoardShim.get_timestamp_channel(self.board_id)

        error = self.load_data(refresh_cache)
        if error is not None:
            return("FATAL: " + error)

    def load_data(self, refresh_cache):
        events = []
        labels = []

        cache_filename = os.path.join(".cache", self.path, self.name + ".npz")
        if (not refresh_cache) and os.path.isfile(cache_filename):
            numpy_data = numpy.load(cache_filename)
            if len(numpy_data) == 2:
                print("Loaded from cache...")
                self.events = numpy_data["events"]
                self.labels = numpy_data["labels"]
                return None

        data_filename = os.path.join(self.path, self.name + "-samples.csv.gz")
        if not os.path.isfile(data_filename):
            return("file not found: " + data_filename)

        events_filename = os.path.join(self.path, self.name + "-events.csv.gz")
        if not os.path.isfile(events_filename):
            return("file not found: " + events_filename)

        event_duration = self.metadata.get("event_duration")
        if event_duration is None:
            return("event_duration undefined in metadata")

        sample_rate = brainflow.board_shim.BoardShim.get_sampling_rate(self.board_id)
        event_size = event_duration * sample_rate

        samples = pandas.read_csv(data_filename, header=None)
        # Apply bandpass filter 1-50
        samples = self.filter_bandpass(samples, 1.0, 50.0)
        samples = self.filter_rolling(samples)
        sample_count, channel_count = samples.shape
        event_limit = sample_count - event_size
        current_sample = 0

        for event in pandas.read_csv(events_filename, header=None, na_filter=False).values:

            # Ignore unlabeled events.
            if event[1] == '':
                continue

            # Walk through the samples to find the timestamp of the next event
            while event[0] > samples.at[current_sample, self.timestamp_channel]:
                current_sample += 1
                if current_sample > event_limit:
                    break

            if current_sample > event_limit:
                print("INFO: Ignoring invalid event (" + event[1] + ":" + str(event[0]) + "): " + "insufficient samples remaining")
                break

            series = samples.iloc[current_sample:current_sample + event_size]

            reason = self.validate_event(series)
            if reason is not None:
                print("INFO: Ignoring invalid event (" + event[1] + ":" + str(event[0]) + "): " + reason)
                continue

            series = self.normalize(series.values)
            events.append(series)
            labels.append(event[1])

        self.events= numpy.array(events)
        self.labels= numpy.array(labels)

        print("Saving cache file: " + cache_filename)
        if not os.path.isdir(os.path.dirname(cache_filename)):
            os.makedirs(os.path.dirname(cache_filename))
        numpy.savez(cache_filename, labels=self.labels, events=self.events)

    def load_metadata(self, filename):
        if not os.path.isfile(filename):
            return("file not found: " + filename)

        with open(filename, mode="r") as metadata_file:
            metadata = json.load(metadata_file)[0]
            metadata_file.close()

        if "labels" in metadata:
            metadata["labels"] = json.loads(metadata["labels"])
        self.metadata = metadata

    def normalize(self, data):
        eeg_channels = brainflow.board_shim.BoardShim.get_eeg_channels(self.board_id)
        print("eeg_channels: " + str(eeg_channels))
        package_num_channel = brainflow.BoardShim.get_package_num_channel(self.board_id)
        print("package_num_channel " + str(package_num_channel))
        data = numpy.transpose(data)
        print("Shape: " + str(data.shape))
        for channel in eeg_channels:
            plt.figure()
            plt.plot(data[channel])
            channel_data = data[channel]
            channel_max = numpy.max(data[channel])
            channel_min = numpy.min(data[channel])
            channel_med = numpy.median(data[channel])
            print("Max: " + str(channel_max) + " Min: " + str(channel_min) + " Med: " + str(channel_med))
            #data[channel] = (data[channel] - channel_med) / (channel_max - channel_min)
            data[channel] = (data[channel] - channel_med) / (channel_max - channel_med)
            plt.figure()
            plt.plot(data[channel])
            plt.show()
        return numpy.transpose(data)

    def validate_event(self, samples):
        package_num = []
        location = None
        # cyton daisy is 0, 2, 4, 8...
        if self.board_id == brainflow.BoardIds.CYTON_DAISY_BOARD.value:
            for i in range(0,255,2):
                package_num.append(i)
        # almost everything else is 0, 1, 2, 3..
        else:
            for i in range(0,255):
                package_num.append(i)
        package_num_channel = brainflow.BoardShim.get_package_num_channel(self.board_id)

        for sample in samples.values:
            if location is None:
                for i in range(len(package_num)):
                    if package_num[i] == int(sample[package_num_channel]):
                        location = i
                if location is None:
                    return "invalid package num channel values"
                continue
            location += 1
            location %= len(package_num)
            if package_num[location] != int(sample[package_num_channel]):
                return "missing sample(s): " + str(package_num[location]) + ".." + str(int(sample[package_num_channel]))

        return None

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("sessions", nargs="+", type=str)
    parser.add_argument("--refresh-cache", action="store_true")
    args = parser.parse_args()

    data = []
    classes = []
    metadata = {}
    sample_size, channels = 0,0
    for target in args.sessions:
        session = Loader()
        error = session.load(target, True)
        if error is not None:
            print("ERROR: unable to load session (" + target + "): " + error)
            continue
        events = session.get_events()
        labels = session.get_labels()
        if len(events) != len(labels):
            print("ERROR: events and labels have different sizes: " + target)
            continue
        _, _sample_size, _channels = numpy.array(events).shape
        if channels == 0:
            sample_size, channels = _sample_size, _channels
        elif (_sample_size != sample_size) or (_channels != channels):
            print("ERROR: session has different sample_size or number of channels:" + target)
            continue
        data.extend(events)
        classes.extend(labels)

    channels -= 1
    for event in range(len(data)):
        data[event] = numpy.delete(data[event], 0, axis=1)
    x_data = numpy.array(data)

    y_index, y_data = numpy.unique(classes, return_inverse=True)

    #while True:
    #    indices = numpy.random.permutation(x_data.shape[0])

    #    o_data = x_data[indices[0]]
    #    print("Shape: " + str(o_data.shape))
    #    plt.title("Label: " + y_index[y_data[indices[0]]])
    #    plt.plot(o_data)
    #    print("Data[0]: %s", x_data[indices[0]][0])
    #    print("Data[1]: %s", x_data[indices[0]][1])
    #    print("Data[2]: %s", x_data[indices[0]][2])
    #    plt.show()


    #n_data = numpy.transpose(o_data)
    ##print("Shape: " + str(n_data.shape))
    ##axs[1].plot(n_data)

    #r_data = n_data
    #for i in range(len(r_data)):
    #    r_max = numpy.max(r_data[i])
    #    r_min = numpy.min(r_data[i])
    #    r_data[i] = (r_data[i] - r_min) / (r_max - r_min)

    #r_data = numpy.transpose(r_data)
    #print("Shape: " + str(r_data.shape))
    #axs[1].plot(r_data)
    #plt.show()

if __name__ == "__main__":
    main()
