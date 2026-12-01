import argparse
import sys
import streamlit as st
import numpy as np
import pandas as pd
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# ==========================================
# 0. FLAG DE EXECUÇÃO E SEED FIXA
# ==========================================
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


# ==========================================
# 1. CONFIGURAÇÃO DAS VARIÁVEIS FUZZY
# ==========================================
idade = ctrl.Antecedent(np.arange(20, 101, 1), "Idade")
dor_peito = ctrl.Antecedent(np.arange(0, 4, 1), "Dor no Peito")
bpm = ctrl.Antecedent(np.arange(40, 201, 1), "BPM")
spo2 = ctrl.Antecedent(np.arange(70, 101, 1), "SpO2")

risco_agudo = ctrl.Consequent(np.arange(0, 101, 1), "Risco Agudo")

idade.automf(3, names=["Jovem", "Adulto", "Idoso"])
dor_peito.automf(3, names=["Nenhuma", "Leve", "Severa"])
bpm.automf(3, names=["Baixo", "Normal", "Alto"])
spo2.automf(3, names=["Critico", "Alerta", "Normal"])
risco_agudo.automf(3, names=["Baixo", "Medio", "Alto"])

regras_cp1 = [
    ctrl.Rule(dor_peito["Nenhuma"] & bpm["Normal"] & spo2["Normal"], risco_agudo["Baixo"]),
    ctrl.Rule(idade["Idoso"] & bpm["Alto"], risco_agudo["Medio"]),
    ctrl.Rule(dor_peito["Severa"] | spo2["Critico"], risco_agudo["Alto"]),
    ctrl.Rule(bpm["Baixo"] & dor_peito["Leve"], risco_agudo["Baixo"]),
    ctrl.Rule(spo2["Alerta"] & dor_peito["Leve"], risco_agudo["Medio"]),
]
ctrl_agudo = ctrl.ControlSystem(regras_cp1)

pressao = ctrl.Antecedent(np.arange(80, 201, 1), "Pressão Arterial Sistólica")
colesterol = ctrl.Antecedent(np.arange(100, 351, 1), "Colesterol Total")
glicemia = ctrl.Antecedent(np.arange(70, 251, 1), "Glicemia")

risco_cronico = ctrl.Consequent(np.arange(0, 101, 1), "Risco Crônico")

pressao.automf(3, names=["Normal", "Elevada", "Hipertensao"])
colesterol.automf(3, names=["Normal", "Limite", "Alto"])
glicemia.automf(3, names=["Normal", "Prediabetes", "Diabetes"])
risco_cronico.automf(3, names=["Baixo", "Medio", "Alto"])

regras_cp2 = [
    ctrl.Rule(pressao["Normal"] & colesterol["Normal"] & glicemia["Normal"], risco_cronico["Baixo"]),
    ctrl.Rule(pressao["Elevada"] | colesterol["Limite"], risco_cronico["Medio"]),
    ctrl.Rule(pressao["Hipertensao"] & colesterol["Alto"], risco_cronico["Alto"]),
    ctrl.Rule(glicemia["Diabetes"] & pressao["Elevada"], risco_cronico["Alto"]),
    ctrl.Rule(colesterol["Normal"] & glicemia["Prediabetes"], risco_cronico["Medio"]),
]
ctrl_cronico = ctrl.ControlSystem(regras_cp2)

in_agudo = ctrl.Antecedent(np.arange(0, 101, 1), "Input Agudo")
in_cronico = ctrl.Antecedent(np.arange(0, 101, 1), "Input Cronico")

diag_final = ctrl.Consequent(np.arange(0, 101, 1), "Diagnostico Final")

in_agudo.automf(3, names=["Baixo", "Medio", "Alto"])
in_cronico.automf(3, names=["Baixo", "Medio", "Alto"])
diag_final.automf(3, names=["Baixo_Risco", "Risco_Moderado", "Risco_Critico"])

regras_cp3 = [
    ctrl.Rule(in_agudo["Baixo"] & in_cronico["Baixo"], diag_final["Baixo_Risco"]),
    ctrl.Rule(in_agudo["Medio"] & in_cronico["Baixo"], diag_final["Risco_Moderado"]),
    ctrl.Rule(in_agudo["Baixo"] & in_cronico["Medio"], diag_final["Risco_Moderado"]),
    ctrl.Rule(in_agudo["Alto"] | in_cronico["Alto"], diag_final["Risco_Critico"]),
    ctrl.Rule(in_agudo["Medio"] & in_cronico["Medio"], diag_final["Risco_Moderado"]),
]
ctrl_final = ctrl.ControlSystem(regras_cp3)


# ==========================================
# 2. MOTOR DE INFERÊNCIA E DADOS MOCKADOS (15 PACIENTES)
# ==========================================
def calcular_caixa1(val_idade: float, val_dor: float, val_bpm: float, val_spo2: float):
    sim_agudo = ctrl.ControlSystemSimulation(ctrl_agudo)
    sim_agudo.input["Idade"] = float(np.clip(val_idade, 20, 100))
    sim_agudo.input["Dor no Peito"] = float(np.clip(val_dor, 0, 3))
    sim_agudo.input["BPM"] = float(np.clip(val_bpm, 40, 200))
    sim_agudo.input["SpO2"] = float(np.clip(val_spo2, 70, 100))
    sim_agudo.compute()
    return float(sim_agudo.output["Risco Agudo"]), sim_agudo


def calcular_caixa2(val_pas: float, val_colesterol: float, val_glicemia: float):
    sim_cronico = ctrl.ControlSystemSimulation(ctrl_cronico)
    sim_cronico.input["Pressão Arterial Sistólica"] = float(np.clip(val_pas, 80, 200))
    sim_cronico.input["Colesterol Total"] = float(np.clip(val_colesterol, 100, 350))
    sim_cronico.input["Glicemia"] = float(np.clip(val_glicemia, 70, 250))
    sim_cronico.compute()
    return float(sim_cronico.output["Risco Crônico"]), sim_cronico


def calcular_diagnostico_completo(
    val_idade: float,
    val_dor: float,
    val_bpm: float,
    val_spo2: float,
    val_pas: float,
    val_colesterol: float,
    val_glicemia: float,
):
    res_agudo, _ = calcular_caixa1(val_idade, val_dor, val_bpm, val_spo2)
    res_cronico, _ = calcular_caixa2(val_pas, val_colesterol, val_glicemia)

    sim_final = ctrl.ControlSystemSimulation(ctrl_final)
    sim_final.input["Input Agudo"] = float(np.clip(res_agudo, 0, 100))
    sim_final.input["Input Cronico"] = float(np.clip(res_cronico, 0, 100))
    sim_final.compute()
    res_final = float(sim_final.output["Diagnostico Final"])

    if res_final >= 65:
        classificacao = "Risco Crítico"
    elif res_final >= 35:
        classificacao = "Risco Moderado"
    else:
        classificacao = "Baixo Risco"

    return res_agudo, res_cronico, res_final, classificacao, sim_final


def gerar_15_pacientes_heart_mock() -> pd.DataFrame:
    pacientes = [
        {"Paciente": "P01 - Arthur Gomes",     "Perfil": "Jovem saudável sem sintomas",          "Idade": 28, "Dor no Peito": 0, "BPM": 72,  "SpO2": 99,  "PAS (mmHg)": 112, "Colesterol": 160, "Glicemia": 85},
        {"Paciente": "P02 - Beatriz Lopes",    "Perfil": "Adulta com sinais e exames normais",   "Idade": 42, "Dor no Peito": 0, "BPM": 78,  "SpO2": 98,  "PAS (mmHg)": 118, "Colesterol": 175, "Glicemia": 92},
        {"Paciente": "P03 - Carlos Eduardo",   "Perfil": "Bradicardia leve sem dor relevante",   "Idade": 34, "Dor no Peito": 1, "BPM": 55,  "SpO2": 98,  "PAS (mmHg)": 115, "Colesterol": 168, "Glicemia": 88},
        {"Paciente": "P04 - Daniela Freitas",  "Perfil": "Check-up preventivo estabilizado",     "Idade": 39, "Dor no Peito": 0, "BPM": 80,  "SpO2": 99,  "PAS (mmHg)": 120, "Colesterol": 180, "Glicemia": 90},
        {"Paciente": "P05 - Eduardo Martins",  "Perfil": "Atleta recreativo sem histórico",      "Idade": 31, "Dor no Peito": 0, "BPM": 68,  "SpO2": 100, "PAS (mmHg)": 110, "Colesterol": 155, "Glicemia": 82},
        {"Paciente": "P06 - Fernanda Prado",   "Perfil": "Colesterol limítrofe e PA elevada",    "Idade": 54, "Dor no Peito": 0, "BPM": 82,  "SpO2": 97,  "PAS (mmHg)": 142, "Colesterol": 225, "Glicemia": 105},
        {"Paciente": "P07 - Gustavo Teixeira", "Perfil": "Pré-diabetes e sinais vitais normais", "Idade": 48, "Dor no Peito": 0, "BPM": 76,  "SpO2": 98,  "PAS (mmHg)": 122, "Colesterol": 185, "Glicemia": 155},
        {"Paciente": "P08 - Helena Duarte",    "Perfil": "Idosa com taquicardia moderada",       "Idade": 78, "Dor no Peito": 0, "BPM": 148, "SpO2": 96,  "PAS (mmHg)": 125, "Colesterol": 190, "Glicemia": 95},
        {"Paciente": "P09 - Igor Santana",     "Perfil": "Queda leve de SpO2 e dor leve",        "Idade": 50, "Dor no Peito": 1, "BPM": 95,  "SpO2": 86,  "PAS (mmHg)": 128, "Colesterol": 195, "Glicemia": 98},
        {"Paciente": "P10 - Juliana Azevedo",  "Perfil": "Risco agudo e crônico moderados",      "Idade": 62, "Dor no Peito": 1, "BPM": 110, "SpO2": 88,  "PAS (mmHg)": 145, "Colesterol": 230, "Glicemia": 140},
        {"Paciente": "P11 - Kleber Moreira",   "Perfil": "Dor torácica severa na triagem",       "Idade": 58, "Dor no Peito": 3, "BPM": 135, "SpO2": 94,  "PAS (mmHg)": 135, "Colesterol": 210, "Glicemia": 110},
        {"Paciente": "P12 - Laura Vasconcelos","Perfil": "Hipóxia crítica (SpO2 baixo)",        "Idade": 67, "Dor no Peito": 2, "BPM": 142, "SpO2": 76,  "PAS (mmHg)": 130, "Colesterol": 200, "Glicemia": 102},
        {"Paciente": "P13 - Marcelo Nogueira", "Perfil": "Hipertensão severa + colesterol alto", "Idade": 64, "Dor no Peito": 0, "BPM": 84,  "SpO2": 97,  "PAS (mmHg)": 185, "Colesterol": 310, "Glicemia": 130},
        {"Paciente": "P14 - Nicole Farias",    "Perfil": "Diabetes descompensado + PA elevada",  "Idade": 61, "Dor no Peito": 1, "BPM": 90,  "SpO2": 95,  "PAS (mmHg)": 150, "Colesterol": 245, "Glicemia": 225},
        {"Paciente": "P15 - Orlando Barbosa",  "Perfil": "Emergência mista (aguda + crônica)",   "Idade": 74, "Dor no Peito": 3, "BPM": 165, "SpO2": 78,  "PAS (mmHg)": 188, "Colesterol": 320, "Glicemia": 215},
    ]

    linhas = []
    for p in pacientes:
        agudo, cronico, final, classificacao, _ = calcular_diagnostico_completo(
            p["Idade"],
            p["Dor no Peito"],
            p["BPM"],
            p["SpO2"],
            p["PAS (mmHg)"],
            p["Colesterol"],
            p["Glicemia"],
        )
        linhas.append({
            **p,
            "Risco Agudo (%)": round(agudo, 2),
            "Risco Crônico (%)": round(cronico, 2),
            "Diagnóstico Final (%)": round(final, 2),
            "Classificação": classificacao,
        })

    return pd.DataFrame(linhas)


def render_diagnostico_final(
    resultado_final: float,
    sim_final=None,
    grafico_grande: bool = False,
    largura_total: bool = False,
):
    st.metric(label="Probabilidade Final de Anomalia Cardíaca", value=f"{resultado_final:.2f}%")

    if resultado_final >= 65:
        st.error("🚨 DIAGNÓSTICO: RISCO CRÍTICO. Encaminhamento emergencial ao cardiologista.")
    elif resultado_final >= 35:
        st.warning("⚠️ DIAGNÓSTICO: RISCO MODERADO. Recomenda-se acompanhamento médico.")
    else:
        st.success("✅ DIAGNÓSTICO: BAIXO RISCO. Sinais e histórico estabilizados.")

    if sim_final is not None:
        st.subheader("Gráfico de Desfuzzificação (Diagnóstico Final)")
        if largura_total:
            col_g, _ = st.columns([1.8, 0.2])
            tamanho_fig = (9.5, 4.2)
            usar_largura_col = True
        else:
            proporcao_col = [2.2, 0.3] if grafico_grande else [1.2, 1]
            tamanho_fig = (8.5, 4.2) if grafico_grande else (6.5, 3.3)
            usar_largura_col = True if grafico_grande else False
            col_g, _ = st.columns(proporcao_col)

        with col_g:
            plt.close("all")
            diag_final.view(sim=sim_final)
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


# ==========================================
# 3. INTERFACE STREAMLIT
# ==========================================
def render_heart_app(use_mock: bool = False, seed: int = SEED, show_mode_toggle: bool = False):
    np.random.seed(seed)

    st.title("Sistema Especialista Hierárquico: Diagnóstico Cardíaco")
    st.markdown("Implementação de Inferência Fuzzy em Cascata (Caixas Pretas).")

    modo_ativo = use_mock
    if show_mode_toggle:
        if "heart_modo_mock" not in st.session_state:
            st.session_state["heart_modo_mock"] = use_mock
        escolha = st.radio(
            "Modo de execução (Diagnóstico Cardíaco):",
            options=["Entrada Manual", "Dados Mockados (15 pacientes)"],
            index=1 if st.session_state["heart_modo_mock"] else 0,
            horizontal=True,
            key="heart_radio_modo",
        )
        st.session_state["heart_modo_mock"] = escolha == "Dados Mockados (15 pacientes)"
        modo_ativo = st.session_state["heart_modo_mock"]

    if not modo_ativo:
        if "val_agudo" not in st.session_state:
            st.session_state["val_agudo"] = None
        if "val_cronico" not in st.session_state:
            st.session_state["val_cronico"] = None

        aba1, aba2, aba3 = st.tabs([
            "🩺 Etapa 1: Triagem (Sinais Vitais)",
            "🩸 Etapa 2: Histórico Metabólico",
            "📊 Etapa 3: Diagnóstico Consolidado",
        ])

        with aba1:
            st.header("Caixa Preta 1: Risco Agudo")
            st.markdown("Simulação de dados extraídos de wearables e triagem inicial.")

            col1, col2 = st.columns(2)
            with col1:
                val_idade = st.number_input("Idade", min_value=20, max_value=100, value=35)
                val_dor = st.slider("Dor no Peito (0: Nenhuma, 3: Severa)", 0, 3, 0)
            with col2:
                val_bpm = st.slider("Frequência Cardíaca (BPM)", 40, 200, 75)
                val_spo2 = st.slider("Oxigenação do Sangue (SpO2 %)", 70, 100, 98)

            if st.button("Processar Triagem (Caixa 1)"):
                resultado, _ = calcular_caixa1(val_idade, val_dor, val_bpm, val_spo2)
                st.session_state["val_agudo"] = resultado

                st.success(f"Cálculo Concluído! Risco Agudo estimado: **{resultado:.2f}%**")
                st.info("Siga para a Etapa 2 (se houver exames) ou vá direto para a Etapa 3.")

        with aba2:
            st.header("Caixa Preta 2: Risco Crônico")
            st.markdown("Inserção de dados laboratoriais do paciente.")

            val_pas = st.slider("Pressão Arterial Sistólica (mmHg)", 80, 200, 120)
            val_colesterol = st.slider("Colesterol Total (mg/dL)", 100, 350, 180)
            val_glicemia = st.slider("Glicemia em Jejum (mg/dL)", 70, 250, 90)

            if st.button("Processar Exames (Caixa 2)"):
                resultado_c, _ = calcular_caixa2(val_pas, val_colesterol, val_glicemia)
                st.session_state["val_cronico"] = resultado_c

                st.success(f"Cálculo Concluído! Risco Crônico estimado: **{resultado_c:.2f}%**")
                st.info("Siga para a Etapa 3 para o cruzamento dos dados.")

        with aba3:
            st.header("Caixa Preta 3: Motor de Decisão Final")
            st.markdown("O sistema recebe os outputs das Etapas 1 e 2 para gerar o diagnóstico definitivo.")

            col_a, col_b = st.columns(2)
            resultado_final = None
            sim_final = None

            with col_a:
                st.write("### Dados Recebidos:")
                if st.session_state["val_agudo"] is not None:
                    st.metric("Output Caixa 1 (Risco Agudo)", f"{st.session_state['val_agudo']:.2f}%")
                else:
                    st.warning("Faltam dados da Etapa 1.")

                if st.session_state["val_cronico"] is not None:
                    st.metric("Output Caixa 2 (Risco Crônico)", f"{st.session_state['val_cronico']:.2f}%")
                else:
                    st.warning("Faltam dados da Etapa 2.")

            with col_b:
                st.write("### Avaliação Especialista:")

                if st.session_state["val_agudo"] is not None:
                    if st.button("Gerar Diagnóstico Final", type="primary"):
                        input_cronico_seguro = (
                            st.session_state["val_cronico"]
                            if st.session_state["val_cronico"] is not None
                            else 0.0
                        )

                        sim_final = ctrl.ControlSystemSimulation(ctrl_final)
                        sim_final.input["Input Agudo"] = st.session_state["val_agudo"]
                        sim_final.input["Input Cronico"] = input_cronico_seguro
                        sim_final.compute()
                        resultado_final = float(sim_final.output["Diagnostico Final"])

                        st.session_state["ultimo_resultado_final"] = resultado_final
                        st.session_state["ultimo_input_agudo_final"] = st.session_state["val_agudo"]
                        st.session_state["ultimo_input_cronico_final"] = input_cronico_seguro
                else:
                    st.info("Execute pelo menos a Etapa 1 para gerar o diagnóstico.")

            if st.session_state.get("ultimo_resultado_final") is not None and st.session_state["val_agudo"] is not None:
                input_cronico_seguro = (
                    st.session_state["val_cronico"]
                    if st.session_state["val_cronico"] is not None
                    else 0.0
                )
                sim_final_plot = ctrl.ControlSystemSimulation(ctrl_final)
                sim_final_plot.input["Input Agudo"] = st.session_state["val_agudo"]
                sim_final_plot.input["Input Cronico"] = input_cronico_seguro
                sim_final_plot.compute()

                st.markdown("---")
                render_diagnostico_final(
                    st.session_state["ultimo_resultado_final"],
                    sim_final=sim_final_plot,
                    grafico_grande=True,
                    largura_total=True,
                )

    else:
        st.header(f"Simulação em Lote: 15 Pacientes Mockados (seed={seed})")
        df_mock = gerar_15_pacientes_heart_mock()

        c1, c2, c3 = st.columns(3)
        c1.metric("Baixo Risco", int((df_mock["Classificação"] == "Baixo Risco").sum()))
        c2.metric("Risco Moderado", int((df_mock["Classificação"] == "Risco Moderado").sum()))
        c3.metric("Risco Crítico", int((df_mock["Classificação"] == "Risco Crítico").sum()))

        st.dataframe(df_mock, use_container_width=True, hide_index=True)

        selecionado = st.selectbox(
            "Inspecionar diagnóstico consolidado de um paciente:",
            options=df_mock["Paciente"].tolist(),
            index=10,
            key="heart_select_paciente",
        )

        linha = df_mock[df_mock["Paciente"] == selecionado].iloc[0]
        agudo_p, cronico_p, final_p, _, sim_final_p = calcular_diagnostico_completo(
            linha["Idade"],
            linha["Dor no Peito"],
            linha["BPM"],
            linha["SpO2"],
            linha["PAS (mmHg)"],
            linha["Colesterol"],
            linha["Glicemia"],
        )
        st.caption(
            f"Perfil: **{linha['Perfil']}** — Caixa 1 (Agudo): `{agudo_p:.2f}%` | Caixa 2 (Crônico): `{cronico_p:.2f}%`"
        )
        render_diagnostico_final(final_p, sim_final_p)

    st.markdown("---")
    st.caption("Protótipo desenvolvido para a disciplina de Lógica Nebulosa - Ciência da Computação (UFF).")


if __name__ == "__main__":
    st.set_page_config(page_title="Sistema Especialista Hierárquico", layout="wide")
    flags = parse_flags()
    render_heart_app(use_mock=flags.mock, seed=SEED, show_mode_toggle=True)