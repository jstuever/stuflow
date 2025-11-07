import datetime
import numpy
import time

import brainflow
import pylsl

def findstream():
    # first resolve an stream on the lab network
    print("looking for an openbci stream...")
    streams = []
    while len(streams) < 1:
      streams = pylsl.resolve_byprop('name', 'openbci', 1, 1)
    print('Found streams: %d' %len(streams))
    # create a new inlet to read from the stream
    return pylsl.StreamInlet(streams[0])

inlet = findstream()
sample_rate = int(inlet.info().nominal_srate())
buffer_size = sample_rate * 3

info_ml = pylsl.StreamInfo(name='bci_ml', type='ML', channel_count=2, channel_format='float32', source_id='bci_ml')
outlet_ml = pylsl.StreamOutlet(info_ml)


brainflow.MLModel.disable_ml_logger()
board_id = brainflow.BoardIds.CYTON_DAISY_BOARD.value
board = brainflow.BoardShim(board_id, brainflow.BrainFlowInputParams())
channels = board.get_eeg_channels(board_id)
#channels = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]

# Initiate concentration
concentration_params = brainflow.BrainFlowModelParams (brainflow.BrainFlowMetrics.CONCENTRATION.value, brainflow.BrainFlowClassifiers.KNN.value)
concentration = brainflow.MLModel (concentration_params)

# Initiate relaxation
relaxation_params = brainflow.BrainFlowModelParams (brainflow.BrainFlowMetrics.RELAXATION.value, brainflow.BrainFlowClassifiers.REGRESSION.value)
relaxation = brainflow.MLModel (relaxation_params)

data = []

while True:
    #time.sleep(.1)

    # Pull sample(s) from the inlet stream
    #sample, timestamp = inlet.pull_sample(timeout=5)
    #sample, timestamp = inlet.pull_sample(timeout=5)
    chunk, timestamps = inlet.pull_chunk()

    # Nothing to do if sample is empty
    if len(chunk) is 0:
        continue

    for sample in chunk:
        data.append(sample)

    # Cannot calculate if there are not enough rows
    if len(data) < buffer_size:
        continue

    # Truncate oldest data
    data = data[len(data)-buffer_size:]

    # Transpose data back into an nparray
    npData = numpy.asarray(data).transpose()

    # Calculate feature_vector
    bands = brainflow.DataFilter.get_avg_band_powers(data=npData, channels=channels, sampling_rate=sample_rate, apply_filter=True)
    feature_vector = numpy.concatenate ((bands[0], bands[1]))

    # Predict concentration
    concentration.prepare ()
    concPrediction = concentration.predict (feature_vector)
    concentration.release ()

    # Predict relaxation
    relaxation.prepare ()
    relaxPrediction = relaxation.predict(feature_vector)
    relaxation.release ()

    # Send predictions on outlet stream
    outlet_ml.push_sample([relaxPrediction, concPrediction])
    print('Rel: %f' % relaxPrediction,
          'Con: %f' % concPrediction,
          end='\r')
