import streamlit as st
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 1. DEFINIÇÃO DAS VARIÁVEIS FUZZY
# ---------------------------------------------------------
# Antecedentes (Entradas)
bpm = ctrl.Antecedent(np.arange(50, 151, 1), 'BPM')
sono = ctrl.Antecedent(np.arange(0, 13, 1), 'Horas de Sono')
tela = ctrl.Antecedent(np.arange(0, 17, 1), 'Horas de Tela')
tensao = ctrl.Antecedent(np.arange(0, 11, 1), 'Tensão Muscular')

# Consequente (Saída)
estresse = ctrl.Consequent(np.arange(0, 101, 1), 'Índice de Estresse')

# ---------------------------------------------------------
# 2. FUNÇÕES DE PERTINÊNCIA (MEMBERSHIP FUNCTIONS)
# ---------------------------------------------------------
# BPM
bpm['normal'] = fuzz.trapmf(bpm.universe, [50, 50, 75, 85])
bpm['levemente_acelerada'] = fuzz.trimf(bpm.universe, [75, 85, 95])
bpm['acelerada'] = fuzz.trapmf(bpm.universe, [85, 95, 150, 150])

# Sono
sono['ruim'] = fuzz.trapmf(sono.universe, [0, 0, 4, 6])
sono['razoavel'] = fuzz.trimf(sono.universe, [5, 6.5, 8])
sono['boa'] = fuzz.trapmf(sono.universe, [7, 8, 12, 12])

# Tela (Trabalho/PC)
tela['aceitavel'] = fuzz.trapmf(tela.universe, [0, 0, 5, 7])
tela['alta'] = fuzz.trimf(tela.universe, [6, 8, 10])
tela['extrema'] = fuzz.trapmf(tela.universe, [9, 11, 16, 16])

# Tensão / Dor de cabeça
tensao['nenhuma'] = fuzz.trapmf(tensao.universe, [0, 0, 2, 4])
tensao['moderada'] = fuzz.trimf(tensao.universe, [3, 5, 7])
tensao['intensa'] = fuzz.trapmf(tensao.universe, [6, 8, 10, 10])

# Estresse (Saída)
estresse['baixo'] = fuzz.trapmf(estresse.universe, [0, 0, 30, 45])
estresse['alerta'] = fuzz.trimf(estresse.universe, [35, 55, 75])
estresse['critico'] = fuzz.trapmf(estresse.universe, [65, 80, 100, 100])

# ---------------------------------------------------------
# 3. BASE DE REGRAS FUZZY
# ---------------------------------------------------------
regra1 = ctrl.Rule(bpm['acelerada'] & sono['ruim'] & tela['extrema'], estresse['critico'])
regra2 = ctrl.Rule(bpm['normal'] & tensao['nenhuma'], estresse['baixo'])
regra3 = ctrl.Rule(sono['razoavel'] & (tensao['moderada'] | tela['alta']), estresse['alerta'])
regra4 = ctrl.Rule(tensao['intensa'] & bpm['acelerada'], estresse['critico'])
regra5 = ctrl.Rule(sono['boa'] & tela['aceitavel'], estresse['baixo'])
regra6 = ctrl.Rule(bpm['levemente_acelerada'] & tela['alta'], estresse['alerta'])
regra7 = ctrl.Rule(sono['ruim'] & tensao['intensa'], estresse['critico'])

# Criação do sistema de controle
sistema_controle = ctrl.ControlSystem([regra1, regra2, regra3, regra4, regra5, regra6, regra7])
simulador_estresse = ctrl.ControlSystemSimulation(sistema_controle)

# ---------------------------------------------------------
# 4. INTERFACE GRÁFICA COM STREAMLIT
# ---------------------------------------------------------
st.set_page_config(page_title="Sistema Especialista Fuzzy", layout="wide")

st.title("🧠 Sistema Especialista Fuzzy: Avaliação de Estresse e Fadiga")
st.markdown("""
Este protótipo utiliza Lógica Nebulosa (*Fuzzy Logic*) para cruzar dados vitais coletados de um smartwatch 
(Amazfit) com dados comportamentais informados pelo usuário, gerando um diagnóstico rápido de risco de exaustão (Burnout).
""")

# Dividindo a tela em colunas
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
        # Passando as entradas para o simulador fuzzy
        simulador_estresse.input['BPM'] = val_bpm
        simulador_estresse.input['Horas de Sono'] = val_sono
        simulador_estresse.input['Horas de Tela'] = val_tela
        simulador_estresse.input['Tensão Muscular'] = val_tensao

        # Computando o resultado
        simulador_estresse.compute()
        resultado = simulador_estresse.output['Índice de Estresse']

        # Exibindo o resultado em destaque
        st.header("Resultado da Inferência")
        st.metric(label="Índice de Estresse Calculado (0 a 100%)", value=f"{resultado:.2f}%")

        # Feedback visual baseado no risco
        if resultado >= 70:
            st.error("🚨 **ALERTA CRÍTICO**: Alto risco de exaustão/burnout. Interrompa as atividades prolongadas e descanse.")
        elif resultado >= 35:
            st.warning("⚠️ **ESTADO DE ALERTA**: Nível de estresse moderado. Sugere-se uma pausa, hidratação e alongamento.")
        else:
            st.success("✅ **BAIXO RISCO**: Condição fisiológica e comportamental normal. Continue suas atividades.")

        # Plotando o gráfico de Desfuzzificação
        st.subheader("Gráfico de Desfuzzificação (Área de Pertinência)")

        # Capturando a figura gerada pelo skfuzzy para renderizar no Streamlit
        estresse.view(sim=simulador_estresse)
        fig = plt.gcf() 
        st.pyplot(fig)
    else:
        st.info("Aguardando inserção dos dados. Ajuste os controles ao lado e clique em 'Calcular Índice de Estresse'.")

st.markdown("---")
st.caption("Protótipo desenvolvido para a disciplina de Lógica Nebulosa - Ciência da Computação (UFF).")
