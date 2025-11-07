.PHONY: session
session:
	./capture.py --session text

.PHONY: train
train:
	./train.py $(./list.py)
