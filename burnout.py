import argparse
import sys
import streamlit as st
import numpy as np
import pandas as pd
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 0. FLAG DE EXECUÇÃO E SEED FIXA
# ---------------------------------------------------------
SEED = 42
np.random.seed(SEED)


def parse_flags():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument(
        "--mock",
        action="store_true",
        default=False,
        help="Inicia com os 15 pacientes mockados em vez da entrada manual.",
    )
    args, _ = parser.parse_known_args(sys.argv[1:])
    return args


# ---------------------------------------------------------
# 1. DEFINIÇÃO DAS VARIÁVEIS FUZZY
# ---------------------------------------------------------
bpm = ctrl.Antecedent(np.arange(50, 151, 1), "BPM")
sono = ctrl.Antecedent(np.arange(0, 13, 1), "Horas de Sono")
tela = ctrl.Antecedent(np.arange(0, 17, 1), "Horas de Tela")
tensao = ctrl.Antecedent(np.arange(0, 11, 1), "Tensão Muscular")

estresse = ctrl.Consequent(np.arange(0, 101, 1), "Índice de Estresse")

# ---------------------------------------------------------
# 2. FUNÇÕES DE PERTINÊNCIA (MEMBERSHIP FUNCTIONS)
# ---------------------------------------------------------
bpm["normal"] = fuzz.trapmf(bpm.universe, [50, 50, 75, 85])
bpm["levemente_acelerada"] = fuzz.trimf(bpm.universe, [75, 85, 95])
bpm["acelerada"] = fuzz.trapmf(bpm.universe, [85, 95, 150, 150])

sono["ruim"] = fuzz.trapmf(sono.universe, [0, 0, 4, 6])
sono["razoavel"] = fuzz.trimf(sono.universe, [5, 6.5, 8])
sono["boa"] = fuzz.trapmf(sono.universe, [7, 8, 12, 12])

tela["aceitavel"] = fuzz.trapmf(tela.universe, [0, 0, 5, 7])
tela["alta"] = fuzz.trimf(tela.universe, [6, 8, 10])
tela["extrema"] = fuzz.trapmf(tela.universe, [9, 11, 16, 16])

tensao["nenhuma"] = fuzz.trapmf(tensao.universe, [0, 0, 2, 4])
tensao["moderada"] = fuzz.trimf(tensao.universe, [3, 5, 7])
tensao["intensa"] = fuzz.trapmf(tensao.universe, [6, 8, 10, 10])

estresse["baixo"] = fuzz.trapmf(estresse.universe, [0, 0, 30, 45])
estresse["alerta"] = fuzz.trimf(estresse.universe, [35, 55, 75])
estresse["critico"] = fuzz.trapmf(estresse.universe, [65, 80, 100, 100])

# ---------------------------------------------------------
# 3. BASE DE REGRAS FUZZY
# ---------------------------------------------------------
regra1 = ctrl.Rule(bpm["acelerada"] & sono["ruim"] & tela["extrema"], estresse["critico"])
regra2 = ctrl.Rule(bpm["normal"] & tensao["nenhuma"], estresse["baixo"])
regra3 = ctrl.Rule(sono["razoavel"] & (tensao["moderada"] | tela["alta"]), estresse["alerta"])
regra4 = ctrl.Rule(tensao["intensa"] & bpm["acelerada"], estresse["critico"])
regra5 = ctrl.Rule(sono["boa"] & tela["aceitavel"], estresse["baixo"])
regra6 = ctrl.Rule(bpm["levemente_acelerada"] & tela["alta"], estresse["alerta"])
regra7 = ctrl.Rule(sono["ruim"] & tensao["intensa"], estresse["critico"])
# A tensão cobre todo o intervalo de entrada. A exceção na regra de baixo
# risco preserva o alerta da regra 6 quando ele já está plenamente ativo.
regra8 = ctrl.Rule(tensao["nenhuma"] & ~(bpm["levemente_acelerada"] & tela["alta"]), estresse["baixo"])
regra9 = ctrl.Rule(tensao["moderada"], estresse["alerta"])
regra10 = ctrl.Rule(tensao["intensa"], estresse["critico"])

sistema_controle = ctrl.ControlSystem([regra1, regra2, regra3, regra4, regra5, regra6, regra7, regra8, regra9, regra10])

# ---------------------------------------------------------
# 4. MOTOR DE INFERÊNCIA E DADOS MOCKADOS (15 PACIENTES)
# ---------------------------------------------------------
def calcular_estresse(val_bpm: float, val_sono: float, val_tela: float, val_tensao: float):
    simulador_estresse = ctrl.ControlSystemSimulation(sistema_controle)
    simulador_estresse.input["BPM"] = float(np.clip(val_bpm, 50, 150))
    simulador_estresse.input["Horas de Sono"] = float(np.clip(val_sono, 0, 12))
    simulador_estresse.input["Horas de Tela"] = float(np.clip(val_tela, 0, 16))
    simulador_estresse.input["Tensão Muscular"] = float(np.clip(val_tensao, 0, 10))

    simulador_estresse.compute()
    resultado = float(simulador_estresse.output["Índice de Estresse"])

    if resultado >= 70:
        classificacao = "Alerta Crítico"
    elif resultado >= 35:
        classificacao = "Estado de Alerta"
    else:
        classificacao = "Baixo Risco"

    return resultado, classificacao, simulador_estresse


def gerar_15_pacientes_mock() -> pd.DataFrame:
    pacientes = [
        {"Paciente": "P01 - Ana Clara",    "Perfil": "Descanso pleno e rotina leve",          "BPM": 62,  "Horas de Sono": 8.5, "Horas de Tela": 4.0,  "Tensão Muscular": 1},
        {"Paciente": "P02 - Bruno Melo",     "Perfil": "Bom sono e sem tensão física",        "BPM": 68,  "Horas de Sono": 8.0, "Horas de Tela": 5.0,  "Tensão Muscular": 0},
        {"Paciente": "P03 - Camila Rocha",   "Perfil": "BPM normal e descanso preservado",      "BPM": 74,  "Horas de Sono": 7.5, "Horas de Tela": 4.5,  "Tensão Muscular": 2},
        {"Paciente": "P04 - Diego Torres",   "Perfil": "Rotina estável com tela moderada",     "BPM": 70,  "Horas de Sono": 8.0, "Horas de Tela": 6.0,  "Tensão Muscular": 1},
        {"Paciente": "P05 - Elena Vaz",      "Perfil": "Recuperação de fim de semana",        "BPM": 65,  "Horas de Sono": 9.0, "Horas de Tela": 3.5,  "Tensão Muscular": 1},
        {"Paciente": "P06 - Felipe Nunes",   "Perfil": "Sono razoável e tela alta",           "BPM": 78,  "Horas de Sono": 6.5, "Horas de Tela": 8.5,  "Tensão Muscular": 3},
        {"Paciente": "P07 - Gabriela Reis",  "Perfil": "BPM levemente acelerado e muita tela",  "BPM": 85,  "Horas de Sono": 7.0, "Horas de Tela": 8.0,  "Tensão Muscular": 3},
        {"Paciente": "P08 - Henrique Lima",  "Perfil": "Sono razoável e tensão moderada",     "BPM": 76,  "Horas de Sono": 6.0, "Horas de Tela": 6.5,  "Tensão Muscular": 5},
        {"Paciente": "P09 - Isabela Costa",  "Perfil": "Jornada de tela prolongada",          "BPM": 82,  "Horas de Sono": 6.5, "Horas de Tela": 9.5,  "Tensão Muscular": 4},
        {"Paciente": "P10 - João Pedro",     "Perfil": "Pré-sobrecarga com fadiga leve",      "BPM": 86,  "Horas de Sono": 6.0, "Horas de Tela": 8.0,  "Tensão Muscular": 5},
        {"Paciente": "P11 - Larissa Mendes", "Perfil": "Colapso: taquicardia, insônia e tela", "BPM": 108, "Horas de Sono": 3.5, "Horas de Tela": 13.0, "Tensão Muscular": 8},
        {"Paciente": "P12 - Mateus Silva",   "Perfil": "Privação de sono + tensão intensa",   "BPM": 92,  "Horas de Sono": 4.0, "Horas de Tela": 10.0, "Tensão Muscular": 9},
        {"Paciente": "P13 - Natália Alves",  "Perfil": "Tensão severa + BPM acelerado",       "BPM": 102, "Horas de Sono": 5.5, "Horas de Tela": 11.0, "Tensão Muscular": 9},
        {"Paciente": "P14 - Otávio Cunha",   "Perfil": "Maratona de telas e exaustão",        "BPM": 98,  "Horas de Sono": 3.0, "Horas de Tela": 14.5, "Tensão Muscular": 8},
        {"Paciente": "P15 - Patrícia Dias",  "Perfil": "Burnout agudo com noites curtas",     "BPM": 112, "Horas de Sono": 2.5, "Horas de Tela": 12.5, "Tensão Muscular": 10},
    ]

    linhas = []
    for p in pacientes:
        indice, classificacao, _ = calcular_estresse(
            p["BPM"], p["Horas de Sono"], p["Horas de Tela"], p["Tensão Muscular"]
        )
        linhas.append({
            **p,
            "Índice de Estresse (%)": round(indice, 2),
            "Classificação": classificacao,
        })

    return pd.DataFrame(linhas)


def render_resultado(resultado: float, simulador_estresse, grafico_grande: bool = False):
    st.header("Resultado da Inferência")
    st.metric(label="Índice de Estresse Calculado (0 a 100%)", value=f"{resultado:.2f}%")

    if resultado >= 70:
        st.error("🚨 **ALERTA CRÍTICO**: Alto risco de exaustão/burnout. Interrompa as atividades prolongadas e descanse.")
    elif resultado >= 35:
        st.warning("⚠️ **ESTADO DE ALERTA**: Nível de estresse moderado. Sugere-se uma pausa, hidratação e alongamento.")
    else:
        st.success("✅ **BAIXO RISCO**: Condição fisiológica e comportamental normal. Continue suas atividades.")

    st.subheader("Gráfico de Desfuzzificação (Área de Pertinência)")
    proporcao_col = [3.0, 0.1] if grafico_grande else [1.2, 1]
    tamanho_fig = (9.5, 4.5) if grafico_grande else (6.5, 3.3)
    usar_largura_col = True if grafico_grande else False

    col_g, _ = st.columns(proporcao_col)
    with col_g:
        plt.close("all")
        estresse.view(sim=simulador_estresse)
        fig = plt.gcf()
        ax = plt.gca()

        for linha in list(ax.lines):
            if len(linha.get_xdata()) == 2 and linha.get_xdata()[0] == linha.get_xdata()[1]:
                linha.remove()

        handles, labels = ax.get_legend_handles_labels()
        filtrados = [(h, l) for h, l in zip(handles, labels) if l != "crisp value"]
        if filtrados:
            ax.legend([h for h, _ in filtrados], [l for _, l in filtrados], loc="upper left")

        fig.set_size_inches(*tamanho_fig)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=usar_largura_col)


# ---------------------------------------------------------
# 5. INTERFACE GRÁFICA COM STREAMLIT
# ---------------------------------------------------------
def render_burnout_app(use_mock: bool = False, seed: int = SEED, show_mode_toggle: bool = False):
    np.random.seed(seed)

    st.title("Sistema Especialista Fuzzy: Avaliação de Estresse e Fadiga")
    st.markdown(
        """
Este protótipo utiliza Lógica Nebulosa (*Fuzzy Logic*) para cruzar dados vitais coletados de um smartwatch
(Amazfit) com dados comportamentais informados pelo usuário, gerando um diagnóstico rápido de risco de exaustão (Burnout).
"""
    )

    modo_ativo = use_mock
    if show_mode_toggle:
        if "burnout_modo_mock" not in st.session_state:
            st.session_state["burnout_modo_mock"] = use_mock
        escolha = st.radio(
            "Modo de execução (Burnout):",
            options=["Entrada Manual", "Dados Mockados (15 pacientes)"],
            index=1 if st.session_state["burnout_modo_mock"] else 0,
            horizontal=True,
            key="burnout_radio_modo",
        )
        st.session_state["burnout_modo_mock"] = escolha == "Dados Mockados (15 pacientes)"
        modo_ativo = st.session_state["burnout_modo_mock"]

    if not modo_ativo:
        col1, col2 = st.columns([1, 2])

        with col1:
            st.header("Entrada de Dados")
            st.markdown("Insira os dados lidos pelo Amazfit e a percepção atual:")

            val_bpm = st.slider("Frequência Cardíaca em Repouso (BPM)", min_value=50, max_value=150, value=75, step=1)
            val_sono = st.slider("Horas de Sono (Última noite)", min_value=0.0, max_value=12.0, value=7.0, step=0.5)
            val_tela = st.slider("Horas de Exposição a Telas hoje", min_value=0.0, max_value=16.0, value=8.0, step=0.5)
            val_tensao = st.slider("Nível de Tensão Muscular/Dor de Cabeça", min_value=0, max_value=10, value=3, step=1)

            processar = st.button("Calcular Índice de Estresse", type="primary")

        with col2:
            if processar:
                resultado, _, sim = calcular_estresse(val_bpm, val_sono, val_tela, val_tensao)
                render_resultado(resultado, sim, grafico_grande=True)
            else:
                st.info("Aguardando inserção dos dados. Ajuste os controles ao lado e clique em 'Calcular Índice de Estresse'.")

    else:
        st.header(f"Simulação em Lote: 15 Pacientes Mockados (seed={seed})")
        df_mock = gerar_15_pacientes_mock()

        c1, c2, c3 = st.columns(3)
        c1.metric("Baixo Risco", int((df_mock["Classificação"] == "Baixo Risco").sum()))
        c2.metric("Estado de Alerta", int((df_mock["Classificação"] == "Estado de Alerta").sum()))
        c3.metric("Alerta Crítico", int((df_mock["Classificação"] == "Alerta Crítico").sum()))

        st.dataframe(df_mock, use_container_width=True, hide_index=True)

        selecionado = st.selectbox(
            "Inspecionar gráfico de desfuzzificação de um paciente:",
            options=df_mock["Paciente"].tolist(),
            index=10,
            key="burnout_select_paciente",
        )

        linha = df_mock[df_mock["Paciente"] == selecionado].iloc[0]
        resultado_p, _, sim_p = calcular_estresse(
            linha["BPM"], linha["Horas de Sono"], linha["Horas de Tela"], linha["Tensão Muscular"]
        )
        st.caption(
            f"Perfil: **{linha['Perfil']}** — BPM: `{linha['BPM']}` | Sono: `{linha['Horas de Sono']}h` | Tela: `{linha['Horas de Tela']}h` | Tensão: `{linha['Tensão Muscular']}`"
        )
        render_resultado(resultado_p, sim_p)

    st.markdown("---")
    st.caption("Protótipo desenvolvido para a disciplina de Lógica Nebulosa - Ciência da Computação (UFF).")


if __name__ == "__main__":
    st.set_page_config(page_title="Sistema Especialista Fuzzy", layout="wide")
    flags = parse_flags()
    render_burnout_app(use_mock=flags.mock, seed=SEED, show_mode_toggle=True)