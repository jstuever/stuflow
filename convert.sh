#!/bin/bash

echo '%OpenBCI Raw EEG Data' > data/session/$1/$1.txt
echo '%Number of channels = 16' >> data/session/$1/$1.txt
echo '%Sample Rate = 125 Hz' >> data/session/$1/$1.txt
echo '%Board = OpenBCI_GUI$BoardCytonSerialDaisy' >> data/session/$1/$1.txt
echo 'Sample Index, EXG Channel 0, EXG Channel 1, EXG Channel 2, EXG Channel 3, EXG Channel 4, EXG Channel 5, EXG Channel 6, EXG Channel 7, EXG Channel 8, EXG Channel 9, EXG Channel 10, EXG Channel 11, EXG Channel 12, EXG Channel 13, EXG Channel 14, EXG Channel 15, Accel Channel 0, Accel Channel 1, Accel Channel 2, Other, Other, Other, Other, Other, Other, Other, Analog Channel 0, Analog Channel 1, Analog Channel 2, Timestamp, Timestamp (Formatted)' >> data/session/$1/$1.txt

zcat data/session/$1/$1-samples.csv.gz >> data/session/$1/$1.txt
