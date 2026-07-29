install:
	@echo "installing"

run:
	@echo "running"

debug:
	@echo "debuging"

clean:
	@echo "cleaning"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

lint:
	@echo "lint checking"

lint-strict:
	@echo "strict lint checking"
