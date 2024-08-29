format:
	@echo "Formatting Python code with Black, excluding migrations, settings, and other non-code files/directories..."
	@black . --exclude '/(migrations|settings.py|venv|__pycache__|\.git|db.sqlite3)'
	
	@echo "Formatting HTML files with djlint..."
	@if command -v djlint >/dev/null 2>&1; then \
		find . -name '*.html' -not -path "./venv/*" -exec djlint --reformat {} +; \
	else \
		echo "djlint is not installed. Skipping HTML formatting."; \
	fi
	
	@if command -v prettier >/dev/null 2>&1; then \
		echo "Formatting CSS files with Prettier..."; \
		prettier --write "**/*.css"; \
	else \
		echo "Prettier is not installed. Skipping CSS formatting."; \
	fi
	
	@if command -v prettier >/dev/null 2>&1; then \
		echo "Formatting Markdown files with Prettier..."; \
		prettier --write "**/*.md"; \
	else \
		echo "Prettier is not installed. Skipping Markdown formatting."; \
	fi