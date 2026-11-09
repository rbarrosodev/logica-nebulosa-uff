import streamlit as st
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# ==========================================
# 1. CONFIGURAÇÃO DAS VARIÁVEIS FUZZY
# ==========================================

# --- CAIXA PRETA 1: SINAIS VITAIS (Risco Agudo) ---
idade = ctrl.Antecedent(np.arange(20, 101, 1), 'Idade')
dor_peito = ctrl.Antecedent(np.arange(0, 4, 1), 'Dor no Peito') # 0: Nenhuma, 1: Leve, 2: Moderada, 3: Severa
bpm = ctrl.Antecedent(np.arange(40, 201, 1), 'BPM')
spo2 = ctrl.Antecedent(np.arange(70, 101, 1), 'SpO2')

risco_agudo = ctrl.Consequent(np.arange(0, 101, 1), 'Risco Agudo')

idade.automf(3, names=['Jovem', 'Adulto', 'Idoso'])
dor_peito.automf(3, names=['Nenhuma', 'Leve', 'Severa'])
bpm.automf(3, names=['Baixo', 'Normal', 'Alto'])
spo2.automf(3, names=['Critico', 'Alerta', 'Normal'])
risco_agudo.automf(3, names=['Baixo', 'Medio', 'Alto'])

# Regras da Caixa 1
regras_cp1 = [
    ctrl.Rule(dor_peito['Nenhuma'] & bpm['Normal'] & spo2['Normal'], risco_agudo['Baixo']),
    ctrl.Rule(idade['Idoso'] & bpm['Alto'], risco_agudo['Medio']),
    ctrl.Rule(dor_peito['Severa'] | spo2['Critico'], risco_agudo['Alto']),
    ctrl.Rule(bpm['Baixo'] & dor_peito['Leve'], risco_agudo['Baixo']),
    ctrl.Rule(spo2['Alerta'] & dor_peito['Leve'], risco_agudo['Medio'])
]
ctrl_agudo = ctrl.ControlSystem(regras_cp1)
sim_agudo = ctrl.ControlSystemSimulation(ctrl_agudo)

# --- CAIXA PRETA 2: HISTÓRICO/METABÓLICO (Risco Crônico) ---
pressao = ctrl.Antecedent(np.arange(80, 201, 1), 'Pressão Arterial Sistólica')
colesterol = ctrl.Antecedent(np.arange(100, 351, 1), 'Colesterol Total')
glicemia = ctrl.Antecedent(np.arange(70, 251, 1), 'Glicemia')

risco_cronico = ctrl.Consequent(np.arange(0, 101, 1), 'Risco Crônico')

pressao.automf(3, names=['Normal', 'Elevada', 'Hipertensao'])
colesterol.automf(3, names=['Normal', 'Limite', 'Alto'])
glicemia.automf(3, names=['Normal', 'Prediabetes', 'Diabetes'])
risco_cronico.automf(3, names=['Baixo', 'Medio', 'Alto'])

# Regras da Caixa 2
regras_cp2 = [
    ctrl.Rule(pressao['Normal'] & colesterol['Normal'] & glicemia['Normal'], risco_cronico['Baixo']),
    ctrl.Rule(pressao['Elevada'] | colesterol['Limite'], risco_cronico['Medio']),
    ctrl.Rule(pressao['Hipertensao'] & colesterol['Alto'], risco_cronico['Alto']),
    ctrl.Rule(glicemia['Diabetes'] & pressao['Elevada'], risco_cronico['Alto']),
    ctrl.Rule(colesterol['Normal'] & glicemia['Prediabetes'], risco_cronico['Medio'])
]
ctrl_cronico = ctrl.ControlSystem(regras_cp2)
sim_cronico = ctrl.ControlSystemSimulation(ctrl_cronico)

# --- CAIXA PRETA 3: CONSOLIDAÇÃO (Diagnóstico Final) ---
# Entradas são os resultados das caixas anteriores
in_agudo = ctrl.Antecedent(np.arange(0, 101, 1), 'Input Agudo')
in_cronico = ctrl.Antecedent(np.arange(0, 101, 1), 'Input Cronico')

diag_final = ctrl.Consequent(np.arange(0, 101, 1), 'Diagnostico Final')

in_agudo.automf(3, names=['Baixo', 'Medio', 'Alto'])
in_cronico.automf(3, names=['Baixo', 'Medio', 'Alto'])
diag_final.automf(3, names=['Baixo_Risco', 'Risco_Moderado', 'Risco_Critico'])

# Regras da Caixa 3 (A Fusão)
regras_cp3 = [
    ctrl.Rule(in_agudo['Baixo'] & in_cronico['Baixo'], diag_final['Baixo_Risco']),
    ctrl.Rule(in_agudo['Medio'] & in_cronico['Baixo'], diag_final['Risco_Moderado']),
    ctrl.Rule(in_agudo['Baixo'] & in_cronico['Medio'], diag_final['Risco_Moderado']),
    ctrl.Rule(in_agudo['Alto'] | in_cronico['Alto'], diag_final['Risco_Critico']),
    ctrl.Rule(in_agudo['Medio'] & in_cronico['Medio'], diag_final['Risco_Moderado'])
]
ctrl_final = ctrl.ControlSystem(regras_cp3)
sim_final = ctrl.ControlSystemSimulation(ctrl_final)


# ==========================================
# 2. INTERFACE STREAMLIT
# ==========================================
st.set_page_config(page_title="Sistema Especialista Hierárquico", layout="wide")

st.title("🫀 Sistema Especialista Hierárquico: Diagnóstico Cardíaco")
st.markdown("Implementação de Inferência Fuzzy em Cascata (Caixas Pretas).")

# Inicializando variáveis de estado para salvar entre as abas
if 'val_agudo' not in st.session_state:
    st.session_state['val_agudo'] = None
if 'val_cronico' not in st.session_state:
    st.session_state['val_cronico'] = None

# Criando as abas
aba1, aba2, aba3 = st.tabs([
    "🩺 Etapa 1: Triagem (Sinais Vitais)", 
    "🩸 Etapa 2: Histórico Metabólico", 
    "📊 Etapa 3: Diagnóstico Consolidado"
])

# --- ABA 1: SINAIS VITAIS ---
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
        sim_agudo.input['Idade'] = val_idade
        sim_agudo.input['Dor no Peito'] = val_dor
        sim_agudo.input['BPM'] = val_bpm
        sim_agudo.input['SpO2'] = val_spo2

        sim_agudo.compute()
        resultado = sim_agudo.output['Risco Agudo']
        st.session_state['val_agudo'] = resultado

        st.success(f"Cálculo Concluído! Risco Agudo estimado: **{resultado:.2f}%**")
        st.info("Siga para a Etapa 2 (se houver exames) ou vá direto para a Etapa 3.")

# --- ABA 2: HISTÓRICO METABÓLICO ---
with aba2:
    st.header("Caixa Preta 2: Risco Crônico")
    st.markdown("Inserção de dados laboratoriais do paciente.")

    val_pas = st.slider("Pressão Arterial Sistólica (mmHg)", 80, 200, 120)
    val_colesterol = st.slider("Colesterol Total (mg/dL)", 100, 350, 180)
    val_glicemia = st.slider("Glicemia em Jejum (mg/dL)", 70, 250, 90)

    if st.button("Processar Exames (Caixa 2)"):
        sim_cronico.input['Pressão Arterial Sistólica'] = val_pas
        sim_cronico.input['Colesterol Total'] = val_colesterol
        sim_cronico.input['Glicemia'] = val_glicemia

        sim_cronico.compute()
        resultado_c = sim_cronico.output['Risco Crônico']
        st.session_state['val_cronico'] = resultado_c

        st.success(f"Cálculo Concluído! Risco Crônico estimado: **{resultado_c:.2f}%**")
        st.info("Siga para a Etapa 3 para o cruzamento dos dados.")

# --- ABA 3: CONSOLIDAÇÃO ---
with aba3:
    st.header("Caixa Preta 3: Motor de Decisão Final")
    st.markdown("O sistema recebe os outputs das Etapas 1 e 2 para gerar o diagnóstico definitivo.")

    col_a, col_b = st.columns(2)

    # Mostrar status das etapas anteriores
    with col_a:
        st.write("### Dados Recebidos:")
        if st.session_state['val_agudo'] is not None:
            st.metric("Output Caixa 1 (Risco Agudo)", f"{st.session_state['val_agudo']:.2f}%")
        else:
            st.warning("Faltam dados da Etapa 1.")

        if st.session_state['val_cronico'] is not None:
            st.metric("Output Caixa 2 (Risco Crônico)", f"{st.session_state['val_cronico']:.2f}%")
        else:
            st.warning("Faltam dados da Etapa 2.")

    with col_b:
        st.write("### Avaliação Especialista:")

        # Permitir rodar se pelo menos a Etapa 1 foi feita (assumindo risco crônico baixo se faltar exame)
        if st.session_state['val_agudo'] is not None:
            if st.button("Gerar Diagnóstico Final", type="primary"):
                # Se o usuário pulou a Etapa 2, assumimos 0 (Baixo) para permitir a execução parcial
                input_cronico_seguro = st.session_state['val_cronico'] if st.session_state['val_cronico'] is not None else 0.0

                sim_final.input['Input Agudo'] = st.session_state['val_agudo']
                sim_final.input['Input Cronico'] = input_cronico_seguro

                sim_final.compute()
                resultado_final = sim_final.output['Diagnostico Final']

                st.metric(label="Probabilidade Final de Anomalia Cardíaca", value=f"{resultado_final:.2f}%")

                if resultado_final >= 65:
                    st.error("🚨 DIAGNÓSTICO: RISCO CRÍTICO. Encaminhamento emergencial ao cardiologista.")
                elif resultado_final >= 35:
                    st.warning("⚠️ DIAGNÓSTICO: RISCO MODERADO. Recomenda-se acompanhamento médico.")
                else:
                    st.success("✅ DIAGNÓSTICO: BAIXO RISCO. Sinais e histórico estabilizados.")
        else:
            st.info("Execute pelo menos a Etapa 1 para gerar o diagnóstico.")
