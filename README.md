<h1>Sistemas Especialistas com Lógica Nebulosa (UFF)</h1>

<p>Protótipos de sistemas de inferência <em>fuzzy</em> (Mamdani) desenvolvidos para a disciplina de <strong>Lógica Nebulosa</strong> do Instituto de Computação da <strong>Universidade Federal Fluminense (UFF)</strong>, utilizando <code>scikit-fuzzy</code> e interface interativa em <code>Streamlit</code>.</p>

<h2>Sobre o Trabalho</h2>

<p>O repositório contém duas aplicações de apoio à decisão baseadas em conjuntos nebulosos e regras especialistas:</p>

<ol>
  <li>
    <strong>Diagnóstico Cardíaco Hierárquico (<code>heart.py</code>):</strong>
    <ul>
      <li>Implementa uma arquitetura de <strong>inferência <em>fuzzy</em> em cascata</strong> composta por três módulos ("caixas pretas"):
        <ul>
          <li><strong>Etapa 1 (Risco Agudo):</strong> avalia sinais vitais e triagem inicial (<code>Idade</code>, <code>Dor no Peito</code>, <code>BPM</code> e <code>SpO2</code>).</li>
          <li><strong>Etapa 2 (Risco Crônico):</strong> avalia histórico laboratorial e metabólico (<code>Pressão Arterial Sistólica</code>, <code>Colesterol Total</code> e <code>Glicemia</code>).</li>
          <li><strong>Etapa 3 (Diagnóstico Consolidado):</strong> funde os índices de saída das duas etapas anteriores para estimar o risco cardíaco final (<code>Baixo Risco</code>, <code>Risco Moderado</code> ou <code>Risco Crítico</code>).</li>
        </ul>
      </li>
    </ul>
  </li>
  <li>
    <strong>Avaliação de Estresse e Burnout (<code>burnout.py</code>):</strong>
    <ul>
      <li>Cruza métricas fisiológicas coletadas por <em>smartwatch</em> (Amazfit) e variáveis comportamentais (<code>BPM em repouso</code>, <code>Horas de Sono</code>, <code>Horas de Tela</code> e <code>Tensão Muscular</code>) para calcular o <strong>Índice de Estresse (0% a 100%)</strong> e exibir o gráfico de desfuzzificação por área de pertinência.</li>
      <li>Sem flags, utiliza os valores inseridos manualmente pelos controles deslizantes da interface. Com a flag <code>--mock</code>, carrega automaticamente <strong>15 pacientes fictícios</strong> (<code>P01</code> a <code>P15</code>, com <em>seed</em> fixa) explorando todos os graus de risco (<strong>Baixo Risco</strong>, <strong>Estado de Alerta</strong> e <strong>Alerta Crítico</strong>).</li>
    </ul>
  </li>
</ol>

<h2>Referência e Datasets Inspiradores</h2>

<ul>
  <li>
    <strong>UCI Heart Disease Dataset (Base de inspiração clínica para <code>heart.py</code>):</strong>
    <ul>
      <li>Detrano, R. et al. (1989). <em>International application of a new probability algorithm for the diagnosis of coronary artery disease</em>. American Journal of Cardiology.</li>
      <li>Repositório oficial: <a href="https://archive.ics.uci.edu/dataset/45/heart+disease" target="_blank">UCI Machine Learning Repository — Heart Disease (ID 45)</a></li>
    </ul>
  </li>
</ul>

<h2>Como Executar</h2>

<h3>Opção 1: Usando o <code>Makefile</code></h3>

<ol>
  <li>Crie o ambiente virtual:
    <pre><code>make venv</code></pre>
  </li>
  <li>Ative o ambiente virtual:
    <pre><code>source .venv/bin/activate</code></pre>
  </li>
  <li>Instale as dependências:
    <pre><code>make setup</code></pre>
  </li>
  <li>Execute uma das aplicações:
    <pre><code>make run-heart
# ou (entrada manual):
make run-burnout
# ou (15 pacientes mockados):
make run-burnout-mock</code></pre>
  </li>
</ol>

<h3>Opção 2: Manualmente</h3>

<ol>
  <li>Crie e ative um ambiente virtual:
    <pre><code>python3 -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1</code></pre>
  </li>
  <li>Instale os pacotes:
    <pre><code>pip install -r requirements.txt</code></pre>
  </li>
  <li>Inicie a interface web:
    <pre><code>streamlit run heart.py
# ou (entrada manual):
streamlit run burnout.py
# ou com a flag --mock (15 pacientes mockados):
streamlit run burnout.py -- --mock</code></pre>
  </li>
</ol>