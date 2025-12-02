# 📊 Dashboard FLIP SAC - Novembro 2025

Dashboard interativo para análise de dados do FLIP SAC usando Streamlit.

## 🚀 Como usar

### Opção 1: Usando os scripts automáticos (Windows)

1. **Instalar dependências**: Clique duas vezes em `install.bat` ou execute no terminal:
   ```bash
   install.bat
   ```

2. **Executar o dashboard**: Clique duas vezes em `run_dashboard.bat` ou execute:
   ```bash
   run_dashboard.bat
   ```

### Opção 2: Comandos manuais

#### 1. Instalar dependências

**No Windows, tente uma dessas opções:**

```bash
# Opção 1 (recomendada)
python -m pip install -r requirements.txt

# Opção 2
pip install -r requirements.txt

# Opção 3 (se tiver Python 3 específico)
pip3 install -r requirements.txt
```

#### 2. Executar o dashboard

```bash
streamlit run dashboard.py
```

**Ou se não funcionar:**

```bash
python -m streamlit run dashboard.py
```

O dashboard será aberto automaticamente no seu navegador (geralmente em `http://localhost:8501`)

## 📋 Funcionalidades

O dashboard oferece várias análises interativas:

### 📊 Métricas Principais
- Total de solicitações
- Quantidade de procedentes e não procedentes
- Taxa de procedência

### 📋 Por Tipo de Serviço
- Gráfico de barras com os tipos de serviço mais solicitados
- Tabela detalhada com contagens
- Análise cruzada por serviço e status final

### 📍 Por Localização
- Top bairros com mais solicitações
- Análise por bairro e tipo de serviço
- Filtros interativos

### 🏢 Por Regional
- Distribuição por regional (gráfico de pizza)
- Gráfico de barras por regional
- Mapa de calor: Regional x Tipo de Serviço

### 📈 Análises Detalhadas
- Evolução temporal das solicitações
- Tempo médio de resolução por tipo de serviço
- Top endereços com mais solicitações
- Exportação de dados filtrados

## 🔍 Filtros Disponíveis

- **Regional**: Filtrar por regional específica
- **Status Final**: Filtrar por status (PROCEDE, NÃO PROCEDE, etc.)

## 📁 Arquivos

- `dashboard.py`: Script principal do dashboard
- `FLIP_SAC_Novembro.csv`: Arquivo de dados (deve estar na mesma pasta)
- `requirements.txt`: Dependências do projeto

## ⚠️ Problemas comuns e soluções

### Erro: "Unknown compiler" ou "subprocess-exited-with-error"

**Problema**: O pandas precisa ser compilado, mas não há compilador C instalado.

**Solução**: Use o script `install_safe.bat` que instala apenas pacotes com wheels pré-compilados:

```bash
install_safe.bat
```

Ou manualmente:

```bash
python -m pip install --only-binary :all: streamlit pandas plotly
```

### Erro: "pip não é reconhecido"

**Solução**: Use `python -m pip` ao invés de apenas `pip`:

```bash
python -m pip install -r requirements.txt
```

### Usando ambiente virtual (.venv)

Se você tem um ambiente virtual, ative-o primeiro:

```bash
# No PowerShell
.venv\Scripts\Activate.ps1

# No CMD
.venv\Scripts\activate.bat

# Depois instale
python -m pip install -r requirements.txt
```

## 💡 Dicas

- Use os filtros na barra lateral para refinar suas análises
- Clique nos gráficos para interagir (zoom, pan, etc.)
- Exporte os dados filtrados usando o botão de download
- Navegue entre as abas para ver diferentes visualizações


