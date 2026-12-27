test:
	cd backend && pytest
data:
	python scripts/generate_data.py
eval: data
	python scripts/run_evaluation.py
