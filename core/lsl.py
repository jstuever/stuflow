import pylsl

class Streamer:

    def __init__(self, name='untitled', channel_type='', channel_count=1, sample_rate=0.0, channel_format='float32'):

        #create StreamInfo
        self.info = pylsl.StreamInfo(name, channel_type, channel_count, sample_rate, channel_format, name)

        #channel locations
        #channels = self.info.desc().append_child('channels')
        #for chan in channel_names:
        #    channel = channels.append_child('channel')
        #    channel.append_child_value('label', chan)
        #    channel.append_child_value('unit', 'microvolts')
        #    channel.append_child_value('type', 'EEG')

        #additional Meta Data
        #self.info.desc().append_child_value('manufacturer','OpenBCI Inc.')

        #create StreamOutlet
        self.outlet = pylsl.StreamOutlet(self.info)

    def stream(self, data, data_transposed, data_buffer, data_buffer_transposed):
        for row in data_transposed:
            self.outlet.push_sample(row)
