import os
import pandas

class Store:
    filename = None

    def __init__(self, filename):
        self.filename = filename
        directory = os.path.dirname(self.filename)
        if not os.path.exists(directory):
            os.makedirs(directory)
        print('Writing file: %s' % self.filename)

    def callback(self, data, data_transposed, data_buffer, data_buffer_transposed):
        self.to_csv(data_transposed)

    def to_csv(self, data):
        dataframe = pandas.DataFrame(data)
        dataframe.to_csv(self.filename, header=False, index=False, mode='a')

    def to_json(self, data):
        dataframe = pandas.DataFrame(data, index=[0]).sort_index(axis=1)
        dataframe.to_json(self.filename, orient='records', indent=4)
