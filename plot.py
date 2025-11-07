#!/usr/bin/env python3
import argparse
import matplotlib.pyplot as plt
import numpy

from session import Loader

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("sessions", nargs="+", type=str)
    parser.add_argument("--refresh-cache", action="store_true")
    args = parser.parse_args()

    data = []
    classes = []
    sample_size, channels = 0,0
    for target in args.sessions:
        session = Loader()
        error = session.load(target, args.refresh_cache)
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

    while True:
        indices = numpy.random.permutation(x_data.shape[0])

        o_data = x_data[indices[0]]
        print("Shape: " + str(o_data.shape))
        plt.title("Label: " + y_index[y_data[indices[0]]])
        plt.plot(o_data)
        print("Data[0]: %s", x_data[indices[0]][0])
        print("Data[1]: %s", x_data[indices[0]][1])
        print("Data[2]: %s", x_data[indices[0]][2])
        plt.show()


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
