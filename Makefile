PYTHON := python3
VENV := .venv
BIN := $(VENV)/bin

.PHONY: help venv setup run run-mock run-heart run-heart-mock run-burnout run-burnout-mock clean

help:
	@echo "Comandos disponiveis:"
	@echo "  make venv             - Cria o ambiente virtual (.venv)"
	@echo "  make setup            - Instala as dependencias no ambiente virtual"
	@echo "  make run              - Inicia o portal unificado (app.py) em modo manual"
	@echo "  make run-mock         - Inicia o portal unificado (app.py) com dados mockados"
	@echo "  make run-heart        - Inicia o sistema cardiaco (entrada manual)"
	@echo "  make run-heart-mock   - Inicia o sistema cardiaco com 15 pacientes mockados"
	@echo "  make run-burnout      - Inicia o sistema de burnout (entrada manual)"
	@echo "  make run-burnout-mock - Inicia o sistema de burnout com 15 pacientes mockados"
	@echo "  make clean            - Remove caches e arquivos temporarios"

venv:
	$(PYTHON) -m venv $(VENV)

setup:
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r requirements.txt

run:
	$(BIN)/streamlit run app.py

run-mock:
	$(BIN)/streamlit run app.py -- --mock

run-heart:
	$(BIN)/streamlit run heart.py

run-heart-mock:
	$(BIN)/streamlit run heart.py -- --mock

run-burnout:
	$(BIN)/streamlit run burnout.py

run-burnout-mock:
	$(BIN)/streamlit run burnout.py -- --mock

clean:
	rm -rf __pycache__ .ipynb_checkpoints