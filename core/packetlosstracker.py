class PacketLossTracker:

    last_sample_index = None
    last_sample_index_location = None
    packets_lost = 0
    packets_received = 0
    sample_index = []

    def __init__(self, sample_index):
        self.sample_index = sample_index

    def add_samples(self, samples):
        self.packets_received += len(samples)

        for sample in samples:

            if self.last_sample_index_location is None:
                # Wait until we start a new sample array.
                if int(sample) == self.sample_index[0]:
                    self.last_sample_index = sample
                    self.last_sample_index_location = 0
                continue

            self.increment_last_sample_index_location()
            samples_lost = 0

            while self.sample_index[self.last_sample_index_location] != int(sample):
                self.increment_last_sample_index_location()
                samples_lost += 1

                if samples_lost > len(self.sample_index):
                    print("Warning: The sample index " + str(sample) + " is not in the list of possible sample indicies.")
                    break

            if samples_lost > 0:
                self.packets_lost += samples_lost

    def increment_last_sample_index_location(self):
        self.last_sample_index_location += 1
        self.last_sample_index_location %= len(self.sample_index)
