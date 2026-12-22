PYTHON ?= python3
VENV ?= .venv
PY := $(VENV)/bin/python
ANDROID_HOME ?= $(HOME)/Android/Sdk
GRADLE := ANDROID_HOME=$(ANDROID_HOME) ./gradlew

.PHONY: help setup-python test test-python test-android db apk release data data-verify clean

help:
	@echo "Targets:"
	@echo "  setup-python  Create .venv and install pipeline dependencies"
	@echo "  data          Download ferheng.db and dictionary.db from the GitHub release"
	@echo "  data-verify   Verify already fetched/assembled data files"
	@echo "  test          Run pipeline and Android unit tests"
	@echo "  db            Rebuild dictionary.db, manifest and Android asset"
	@echo "  apk           Build the debug APK"
	@echo "  release       Build release AAB/APK (R8; signs when FERHENG_* env is set)"
	@echo "  clean         Remove build outputs and the Python virtualenv"

setup-python:
	$(PYTHON) -m venv $(VENV)
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt

test-python:
	cd pipeline && ../$(PY) -m unittest discover -s . -p "test_*.py" -v

test-android:
	cd android && $(GRADLE) testDebugUnitTest --console=plain

test: test-python test-android

data:
	$(PY) data/fetch_data.py all

data-verify:
	$(PY) data/fetch_data.py --verify

db:
	$(PY) pipeline/build_dictionary_db.py --force
	cp artifacts/dictionary.db android/app/src/main/assets/database/dictionary.db

apk:
	cd android && $(GRADLE) assembleDebug --console=plain
	@echo "APK: android/app/build/outputs/apk/debug/app-debug.apk"

release:
	cd android && $(GRADLE) bundleRelease assembleRelease --console=plain

clean:
	-cd android && $(GRADLE) clean --console=plain
	rm -rf pipeline/__pycache__ scraper/__pycache__ data/__pycache__
	rm -rf $(VENV)
