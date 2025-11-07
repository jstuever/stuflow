FROM docker.io/tensorflow/tensorflow:latest-gpu

RUN pip install pandas-datareader brainflow
