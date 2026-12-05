test:
	pytest -q
train:
	python train.py
serve:
	uvicorn src.main:app --host 0.0.0.0 --port 8000
