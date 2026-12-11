.PHONY: all validate test demo
all:
	./bootstrap.sh
validate:
	python3 -m engine validate
test:
	python3 -m unittest discover -s tests -v
demo:
	python3 -m engine demo
