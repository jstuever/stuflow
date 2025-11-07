This is a personal project where I experiment with creating a computer interface by pairing brain computer interface (BCI) hardware with artificial intelligence (AI). The project can be broken down into three segments: 1) gathering and storing the data from the hardware, 2) training AI models on the stored data, and 3) using those models on live data to produce a usable computer interface. So far, I have added the functionality to gather EEG data from an OpenBCI board as well as the basic functionality to train AI models on that data. I have spent the past few years collecting terrabytes of data and experimenting with various models. I realize my success here is most likely limited by the resolution of the hardware. As a result, I have not started work on using those models on live data.

I decided it was time to share my code and experience with others. It started as a private repository stored locally. Because it contained personal and sensitive information, I needed to sanitize the files before committing them into this new, clean repository. As a result, the git history of the original project was not included. The following timeline includes notable changes from the original repository as well as other relevant events.


- Mar 19 2024 - present: experiment with existing LLMs such as [Granite](https://www.ibm.com/granite) and [Mistral](https://huggingface.co/mistralai). Continue gathering data via the default and text sessions and experiment training custom models using [PyTorch](https://github.com/pytorch/pytorch) and [TensorFlow](https://github.com/tensorflow/tensorflow).
- Mar 31 2024: requirements.txt - to facilitate with venv usage.
- Mar 19 2024: nvidia-container-toolkit - pods.sh to use the nvidia-container-toolkit.
- Mar 6 2024: [ansible-role-nvidia-container-toolkit](https://github.com/jstuever/ansible-role-nvidia-container-toolkit) - an Ansible module for configuring nvidia-container-toolkit.

- Dec 10 2020 - Mar 6 2024: continue gathering data via the default and text sessions and experiment training custom models using [PyTorch](https://github.com/pytorch/pytorch) and [TensorFlow](https://github.com/tensorflow/tensorflow)
- Dec 10 2020: DeepConvNet model - experiment training data using a [DeepConvNet](https://github.com/vlawhern/arl-eegmodels) model.
- Dec 10 2020: EEGNet model - experiment training data using an [EEGNet](https://github.com/vlawhern/arl-eegmodels) model.
- Dec 03 2020: RNN model - experiment training data using an [Reoccurent Nural Network](https://en.wikipedia.org/wiki/Recurrent_neural_network) model.
- Nov 30 2020: config - default the values for session prompts from ~/.config/stuflow.
- Nov 30 2020: cache - save and re-use cached session data after pre-processing the raw data.
- Nov 28 2020: pod.sh - facilitate training within linux containers.
- Nov 28 2020: train.py - train models using the captured data.
- Nov 27 2020: list.py - list stored sessions with the ability to filter them based on their metadata.
- Nov 27 2020: text session - capture labelled data while a set of words are displayed on the screen one at a time in random order.
- Nov 27 2020: default session - capture unlabelled data continuously until aborted (ctrl-c).
- Nov 27 2020: sessions - a pluggable infrastructure to capture data under prescribed conditions.
- Nov 14 2020: packet loss - track packet loss from BCI hardware.
- Nov 14 2020: eeg metrics - an eeg metrics interface to OpenBCI via Brainflow.
- Nov 14 2020: Brainflow streaming - brainflow native streaming functionality.
- Nov 13 2020: watch.py - display generic statistics of the Brainflow streaming data.
- Nov 12 2020: labstreaminglayer integration- stream the Brainflow data to other processes and/or computers over tcp via [lab streaming layer](https://github.com/labstreaminglayer/pylsl). This enables the BCI hardware to exist on one computer while the file storage (and eventually the live data processing) happens on another.
- Nov 8 2020: initial commit - a simple interface to [OpenBCI](https://openbci.com/) via [Brainflow](https://github.com/brainflow-dev/brainflow) and the ability to control an LED with a [RaspBerry Pi](https://www.raspberrypi.com).
- Oct 21 2020: obtained an [OpenBCI](https://openbci.com/) Ultracortex EEG Headset with a Cyton board and daisy extension.

- Oct 4 2019 - Oct 21 2020: experiment training models using [PyTorch](https://github.com/pytorch/pytorch) and [TensorFlow](https://github.com/tensorflow/tensorflow).
- Oct 4 2019: [ansible-role-nvidia-drivers](https://github.com/jstuever/ansible-role-nvidia-drivers) - an Ansible module for installing and configuring NVIDIA CUDA.
- Oct 4 2019: [ansible-role-nvidia-container-runtime-hook](https://github.com/jstuever/ansible-role-nvidia-container-runtime-hook) - an Ansible module for installing and configuring nvidia-container-runtime-hook.
- Oct 4 2019: [ansible-role-epel](https://github.com/jstuever/ansible-role-epel) - an Ansible module for adding the [Extra Package for Enterprise Linux](https://docs.fedoraproject.org/en-US/epel/) package repository.