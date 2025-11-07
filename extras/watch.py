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
nominal_srate = int(inlet.info().nominal_srate())
print('Sample Rate: %s' % nominal_srate)

while True:
  sample, timestamp = inlet.pull_sample(timeout=1)
  if(sample != None):
      print(sample)
