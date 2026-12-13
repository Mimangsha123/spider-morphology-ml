# Reproduce everything: make all   (inside the spider-morphology-ml environment)
PY ?= python

.PHONY: all data evaluate notebook shap diagnostics key models guides android-assets apk test
all: data evaluate notebook shap diagnostics key models android-assets

data:
	$(PY) src/prepare_data.py

evaluate:
	$(PY) src/train_evaluate.py

notebook:
	$(PY) src/reproduce_notebook.py

shap:
	$(PY) src/explain_shap.py

diagnostics:
	$(PY) src/data_diagnostics.py

key:
	$(PY) src/build_key.py

models:
	$(PY) src/build_ml_models.py

# Web-sized picture guides (docs/guide/) from the source PNGs in "Pic web/".
guides:
	$(PY) src/build_guides.py

# Copy docs/ into the Android project's assets (see android/README.md).
android-assets:
	$(PY) src/sync_android_assets.py

# Debug APK -> android/app/build/outputs/apk/debug/. Needs a JDK and the Android SDK.
apk: android-assets
	cd android && if [ -x ./gradlew ]; then ./gradlew assembleDebug; else gradle assembleDebug; fi

test:
	$(PY) -m pytest -q
