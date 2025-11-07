#!/bin/bash

IMAGE_NAME="${IMAGE_NAME:-stuflow}"


if [ "$1" == "train" ]; then
    podman run --volume ${PWD}:/mnt:Z -w /mnt \
	--device nvidia.com/gpu=all \
	--security-opt=label=disable \
	-it --rm localhost/${IMAGE_NAME}:latest \
	/mnt/train.py $(./list.py)
elif [ "$1" == "shell" ]; then
    podman run --volume ${PWD}:/mnt:Z -w /mnt \
	--device nvidia.com/gpu=all \
	--security-opt=label=disable \
	-it --rm localhost/${IMAGE_NAME}:latest \
	bash
elif [ "$1" == "smi" ]; then
    podman run --volume ${PWD}:/mnt:Z -w /mnt \
	--device nvidia.com/gpu=all \
	--security-opt=label=disable \
	-it --rm localhost/${IMAGE_NAME}:latest \
	nvidia-smi -l
elif [ "$1" == "build" ]; then
    podman build --tag=${IMAGE_NAME}:latest --file Containerfile
    exit
fi
