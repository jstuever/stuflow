#!/usr/bin/env python3
import argparse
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
    #    #data[event] = numpy.transpose(data[event])
    #    frames = []
    #    for sample in range(len(data[event]) - channels):
    #        frames.append(data[event][sample:sample+channels])
    #    data[event] = frames

    x_data = numpy.array(data)
    x_data = x_data.reshape(x_data.shape[0], channels, sample_size, 1)
    #tensorflow.keras.set_image_data_format('channels_last')
    y_index, y_data = numpy.unique(classes, return_inverse=True)

    indices = numpy.random.permutation(x_data.shape[0])
    i_split = round(len(indices) * 0.8)

    i_train, i_test = indices[:i_split], indices[i_split:]

    x_train, x_test = x_data[i_train,:], x_data[i_test,:]
    y_train, y_test = y_data[i_train], y_data[i_test]

    print(x_train.shape)
    import tensorflow

    # EEGNet
    # https://github.com/vlawhern/arl-eegmodels
    # https://github.com/vlawhern/arl-eegmodels/blob/master/examples/ERP.py

    kern_length = int(sample_size / 2)
    dropout_rate = 0.5
    norm_rate = 0.25
    F1 = 8 #Input filters
    D = 2 #Output filters
    F2 = int(F1 * D) #Pointwise filters
    model = tensorflow.keras.models.Sequential()
    model.add(tensorflow.keras.layers.Input(shape=(channels, sample_size, 1)))
    model.add(tensorflow.keras.layers.Conv2D(F1, (1, kern_length), padding = 'same', input_shape = (channels, sample_size, 1), use_bias = False))
    model.add(tensorflow.keras.layers.BatchNormalization())
    model.add(tensorflow.keras.layers.DepthwiseConv2D((channels, 1), use_bias = False, depth_multiplier = D, depthwise_constraint = tensorflow.keras.constraints.max_norm(1.)))
    model.add(tensorflow.keras.layers.BatchNormalization())
    model.add(tensorflow.keras.layers.Activation('elu'))
    model.add(tensorflow.keras.layers.AveragePooling2D((1, 8)))
    model.add(tensorflow.keras.layers.SpatialDropout2D(dropout_rate))
#    model.add(tensorflow.keras.layers.SeparableConv2D(F2, (1, 16), use_bias = False, padding = 'same'))
    model.add(tensorflow.keras.layers.BatchNormalization())
    model.add(tensorflow.keras.layers.Activation('elu'))
    model.add(tensorflow.keras.layers.AveragePooling2D((1, 16)))
    model.add(tensorflow.keras.layers.SpatialDropout2D(dropout_rate))
    model.add(tensorflow.keras.layers.Flatten(name = 'flatten'))
    model.add(tensorflow.keras.layers.Dense(len(y_index), name = 'dense', kernel_constraint = tensorflow.keras.constraints.max_norm(norm_rate)))
    model.add(tensorflow.keras.layers.Activation('softmax', name = 'softmax'))
    model.compile(optimizer='adam', loss=tensorflow.keras.losses.SparseCategoricalCrossentropy(), metrics=['accuracy'])

    # DeepConvNet
    # https://github.com/vlawhern/arl-eegmodels

    #dropout_rate = 0.5
    #norm_rate = 0.25
    #model = tensorflow.keras.models.Sequential()
    #model.add(tensorflow.keras.layers.Input(shape=(channels, sample_size, 1)))
    #model.add(tensorflow.keras.layers.Conv2D(25, (1, 10), input_shape = (channels, sample_size, 1), kernel_constraint = tensorflow.keras.constraints.max_norm(2., axis=(0,1,2))))
    #model.add(tensorflow.keras.layers.Conv2D(25, (channels, 1), kernel_constraint = tensorflow.keras.constraints.max_norm(2., axis=(0,1,2))))
    #model.add(tensorflow.keras.layers.BatchNormalization(epsilon=1e-05, momentum=0.1))
    #model.add(tensorflow.keras.layers.Activation('elu'))
    #model.add(tensorflow.keras.layers.MaxPooling2D(pool_size=(1, 2), strides=(1, 2)))
    #model.add(tensorflow.keras.layers.SpatialDropout2D(dropout_rate))
    #model.add(tensorflow.keras.layers.Conv2D(50, (1, 10),  kernel_constraint = tensorflow.keras.constraints.max_norm(2., axis=(0,1,2))))
    #model.add(tensorflow.keras.layers.BatchNormalization(epsilon=1e-05, momentum=0.1))
    #model.add(tensorflow.keras.layers.Activation('elu'))
    #model.add(tensorflow.keras.layers.MaxPooling2D(pool_size=(1, 2), strides=(1, 2)))
    #model.add(tensorflow.keras.layers.SpatialDropout2D(dropout_rate))
    #model.add(tensorflow.keras.layers.Conv2D(100, (1, 10),  kernel_constraint = tensorflow.keras.constraints.max_norm(2., axis=(0,1,2))))
    #model.add(tensorflow.keras.layers.BatchNormalization(epsilon=1e-05, momentum=0.1))
    #model.add(tensorflow.keras.layers.Activation('elu'))
    #model.add(tensorflow.keras.layers.MaxPooling2D(pool_size=(1, 2), strides=(1, 2)))
    #model.add(tensorflow.keras.layers.SpatialDropout2D(dropout_rate))
    #model.add(tensorflow.keras.layers.Conv2D(200, (1, 10),  kernel_constraint = tensorflow.keras.constraints.max_norm(2., axis=(0,1,2))))
    #model.add(tensorflow.keras.layers.BatchNormalization(epsilon=1e-05, momentum=0.1))
    #model.add(tensorflow.keras.layers.Activation('elu'))
    #model.add(tensorflow.keras.layers.MaxPooling2D(pool_size=(1, 2), strides=(1, 2)))
    #model.add(tensorflow.keras.layers.SpatialDropout2D(dropout_rate))
    #model.add(tensorflow.keras.layers.Flatten(name = 'flatten'))
    #model.add(tensorflow.keras.layers.Dense(len(y_index), name = 'dense', kernel_constraint = tensorflow.keras.constraints.max_norm(norm_rate)))
    #model.add(tensorflow.keras.layers.Activation('softmax', name = 'softmax'))
    #model.compile(optimizer='adam', loss=tensorflow.keras.losses.SparseCategoricalCrossentropy(), metrics=['accuracy'])

    #model = tensorflow.keras.models.Sequential()
    #model.add(tensorflow.keras.layers.Input(shape=(sample_size, channels-1)))
    #model.add(tensorflow.keras.layers.Input(shape=(sample_size, channels)))
    #model.add(tensorflow.keras.layers.Input(shape=(channels, sample_size)))
    #model.add(tensorflow.keras.layers.Input(shape=(sample_size, channels, channels)))
    #model.add(tensorflow.keras.layers.Activation(tensorflow.keras.backend.square))
    #model.add(tensorflow.keras.layers.BatchNormalization())
    #model.add(tensorflow.keras.layers.SimpleRNN(channels * channels))
    #for i in range(1):
    #    model.add(tensorflow.keras.layers.Dense(channels * channels, activation='relu'))
    #    model.add(tensorflow.keras.layers.Dropout(0.2))
    #model.add(tensorflow.keras.layers.Dense(len(y_index), activation='softmax'))

    #model.compile(optimizer='adam',
    #              loss=tensorflow.keras.losses.SparseCategoricalCrossentropy(),
    #              metrics=['accuracy'])

    model.fit(x_train, y_train, epochs=3)

    loss, accuracy = model.evaluate(x_test,  y_test, verbose=2)
    print("Events: " + str(x_data.shape[0]))
    #print("Samples: " + str(x_data.shape[0] * x_data.shape[1]))
    print("Samples: " + str(x_data.shape[0] * x_data.shape[2]))
    print("Categories: " + ",".join(y_index))
    print("Accuracy: " + str(accuracy))
    print("Probabiliy: " + str(1/len(y_index)))

if __name__ == "__main__":
    main()
