import RPi.GPIO as GPIO
import time

from pylsl import StreamInlet, resolve_byprop

pin=16

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(pin,GPIO.OUT)

LED=False

def findstream():
  # first resolve an ML stream on the lab network
  print("looking for an ML stream...")
  streams = []
  while len(streams) < 1:
    streams = resolve_byprop('type', 'ML', 1, 1)
  print('Found streams: %d' %len(streams))
  # create a new inlet to read from the stream
  return StreamInlet(streams[0])

def led_on():
  global LED
  if(LED == False):
    GPIO.output(pin,GPIO.HIGH)
    LED = GPIO.input(pin)

def led_off():
  global LED
  if(LED == True):
    GPIO.output(pin,GPIO.LOW)
    LED = GPIO.input(pin)

inlet = findstream()

while True:
  sample, timestamp = inlet.pull_sample(timeout=1)
  if(sample != None):
    print("Focus: {:%}".format(sample[0]),
          "Relax: {:%}".format(sample[1]),
          'LED: %f' % LED,
          end='\r')
    #if(sample[0] > 0.2):
    if(sample[1] > 0.9):
      led_on()
    else:
      led_off()
  else:
    led_off()
    inlet = findstream()
