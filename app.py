import argparse
import sys
import streamlit as st

from burnout import SEED as BURNOUT_SEED, render_burnout_app
from heart import SEED as HEART_SEED, render_heart_app


def parse_flags():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument(
        "--mock",
        action="store_true",
        default=False,
        help="Inicia com dados mockados em vez da entrada manual.",
    )
    args, _ = parser.parse_known_args(sys.argv[1:])
    return args


FLAGS = parse_flags()
st.set_page_config(page_title="Sistemas Especialistas Fuzzy - UFF", layout="wide")

if "modo_mock" not in st.session_state:
    st.session_state["modo_mock"] = FLAGS.mock

app_escolhido = st.sidebar.radio(
    "Selecione o sistema:",
    options=["Estresse e Burnout", "Diagnóstico Cardíaco"],
)

escolha_modo = st.sidebar.radio(
    "Modo de dados:",
    options=["Entrada Manual", "Dados Mockados"],
    index=1 if st.session_state["modo_mock"] else 0,
)
st.session_state["modo_mock"] = escolha_modo == "Dados Mockados"

if app_escolhido == "Estresse e Burnout":
    render_burnout_app(use_mock=st.session_state["modo_mock"], seed=BURNOUT_SEED)
else:
    render_heart_app(use_mock=st.session_state["modo_mock"], seed=HEART_SEED)