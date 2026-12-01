<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
</head>
<body>

<h1>Sistemas Especialistas Fuzzy — Avaliação de Estresse e Diagnóstico Cardíaco</h1>

<p>
  Projeto desenvolvido para a disciplina de <strong>Lógica Nebulosa</strong> do curso de Ciência da Computação da
  <strong>Universidade Federal Fluminense (UFF)</strong>. O repositório reúne dois sistemas especialistas baseados em
  inferência <strong>Mamdani</strong> com <code>scikit-fuzzy</code> e interface interativa em <code>Streamlit</code>:
</p>

<ul>
  <li><strong>Estresse e Fadiga (<code>burnout.py</code>):</strong> avalia o risco de exaustão/burnout combinando dados fisiológicos de smartwatch (Amazfit) e percepção comportamental.</li>
  <li><strong>Diagnóstico Cardíaco Hierárquico (<code>heart.py</code>):</strong> estrutura a inferência em cascata em três etapas (risco agudo, risco crônico e consolidação final), com variáveis inspiradas em indicadores clínicos como o conjunto de dados <em>UCI Heart Disease</em>.</li>
  <li><strong>Portal Unificado (<code>app.py</code>):</strong> permite alternar entre os sistemas e entre os modos de dados diretamente pela interface gráfica, sem reiniciar o servidor no terminal.</li>
</ul>

<h2>Estrutura do Projeto</h2>

<pre><code>logica-nebulosa-uff/
├── app.py           # Portal unificado com seletor de sistema e alternância de modo na UI
├── burnout.py       # Sistema especialista de estresse/fadiga + simulação em lote (15 pacientes)
├── heart.py         # Sistema especialista cardíaco em 3 etapas + simulação em lote (15 pacientes)
├── Makefile         # Automação de ambiente virtual, instalação, execução e limpeza
├── requirements.txt # Dependências do projeto
└── README.md        # Documentação do projeto
</code></pre>

<h2>Ambiente e Instalação</h2>

<p>
  Para evitar conflitos de instalação no <strong>macOS</strong>, utilize versões compatíveis de <code>scipy</code> e
  <code>numpy</code> no <code>requirements.txt</code>:
</p>

<pre><code>streamlit
numpy&gt;=1.26.0
scipy&gt;=1.13.0
pandas
scikit-fuzzy
matplotlib
</code></pre>

<p>Crie o ambiente virtual e instale as dependências via <code>Makefile</code>:</p>

<pre><code>make venv
make setup
</code></pre>

<h2>Como Executar</h2>

<p>
  Tanto o portal unificado quanto os módulos individuais aceitam a flag <code>--mock</code> para definir o modo inicial
  (<strong>Entrada Manual</strong> por padrão ou <strong>Dados Mockados (15 pacientes)</strong> com <code>SEED = 42</code>).
  Durante a execução no navegador, você pode alternar entre <em>Entrada Manual</em> e <em>Dados Mockados</em> (e, no
  <code>app.py</code>, trocar entre <em>Estresse e Burnout</em> e <em>Diagnóstico Cardíaco</em>) na própria interface,
  sem encerrar o processo no terminal.
</p>

<h3>Via Makefile</h3>

<table>
  <thead>
    <tr>
      <th>Comando</th>
      <th>Descrição</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>make run</code></td>
      <td>Inicia o portal unificado (<code>app.py</code>) em entrada manual</td>
    </tr>
    <tr>
      <td><code>make run-mock</code></td>
      <td>Inicia o portal unificado (<code>app.py</code>) com 15 pacientes mockados</td>
    </tr>
    <tr>
      <td><code>make run-burnout</code></td>
      <td>Inicia o sistema de estresse/burnout em entrada manual</td>
    </tr>
    <tr>
      <td><code>make run-burnout-mock</code></td>
      <td>Inicia o sistema de estresse/burnout com 15 pacientes mockados</td>
    </tr>
    <tr>
      <td><code>make run-heart</code></td>
      <td>Inicia o sistema cardíaco em entrada manual</td>
    </tr>
    <tr>
      <td><code>make run-heart-mock</code></td>
      <td>Inicia o sistema cardíaco com 15 pacientes mockados</td>
    </tr>
    <tr>
      <td><code>make clean</code></td>
      <td>Remove diretórios de cache e arquivos temporários</td>
    </tr>
  </tbody>
</table>

<h3>Execução Direta no Terminal</h3>

<pre><code># Portal unificado
streamlit run app.py
streamlit run app.py -- --mock

# Módulos independentes
streamlit run burnout.py
streamlit run burnout.py -- --mock
streamlit run heart.py
streamlit run heart.py -- --mock
</code></pre>

<h2>Detalhes dos Módulos</h2>

<h3>1. Avaliação de Estresse e Fadiga (<code>burnout.py</code>)</h3>

<ul>
  <li><strong>Entradas:</strong> <code>BPM</code> (50–150), <code>Horas de Sono</code> (0–12), <code>Horas de Tela</code> (0–16) e <code>Tensão Muscular</code> (0–10).</li>
  <li><strong>Saída:</strong> <code>Índice de Estresse</code> (0–100%), classificado em <em>Baixo Risco</em>, <em>Estado de Alerta</em> ou <em>Alerta Crítico</em>.</li>
  <li><strong>Modo Mockado:</strong> gera de forma determinística (<code>SEED = 42</code>) 15 perfis distribuídos entre baixo risco, estado de alerta e alerta crítico, com tabela consolidada e inspeção individual do gráfico de pertinência.</li>
</ul>

<h3>2. Diagnóstico Cardíaco Hierárquico (<code>heart.py</code>)</h3>

<ul>
  <li><strong>Etapa 1 — Risco Agudo:</strong> avalia <code>Idade</code>, <code>Dor no Peito</code>, <code>BPM</code> e <code>SpO2</code>.</li>
  <li><strong>Etapa 2 — Risco Crônico:</strong> avalia <code>Pressão Arterial Sistólica</code>, <code>Colesterol Total</code> e <code>Glicemia</code>.</li>
  <li><strong>Etapa 3 — Diagnóstico Final:</strong> consolida as saídas das etapas anteriores para estimar a probabilidade final de anomalia cardíaca (<em>Baixo Risco</em>, <em>Risco Moderado</em> ou <em>Risco Crítico</em>).</li>
  <li><strong>Modo Mockado:</strong> avalia 15 pacientes simulados com <code>SEED = 42</code>, exibindo métricas por faixa de risco, tabela completa e inspeção do gráfico de saída.</li>
</ul>

<h2>Interface e Visualização</h2>

<ul>
  <li>O estado do modo de dados é gerenciado via <code>st.session_state</code>, permitindo alternar entre entrada manual e simulação em lote na própria tela.</li>
  <li>Os gráficos gerados com <code>matplotlib</code> ajustam o posicionamento da legenda para não cobrir as curvas/áreas de pertinência, ocultam a linha do <em>crisp value</em> quando desejado e utilizam dimensões ampliadas nas telas de entrada manual.</li>
</ul>

</body>
</html>