import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import re
import io

# Configuração da página
st.set_page_config(
    page_title="Dashboard FLIP SAC - Novembro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título principal
st.title("📊 Dashboard FLIP SAC - Novembro 2025")
st.markdown("---")

# Carregar dados
@st.cache_data
def load_data():
    try:
        # Tentar ler com encoding UTF-8 primeiro
        df = pd.read_csv('FLIP_SAC_Novembro.csv', sep=';', encoding='utf-8')
    except:
        try:
            # Se falhar, tentar com latin-1
            df = pd.read_csv('FLIP_SAC_Novembro.csv', sep=';', encoding='latin-1')
        except:
            # Última tentativa com cp1252
            df = pd.read_csv('FLIP_SAC_Novembro.csv', sep=';', encoding='cp1252')
    
    return df

df = load_data()

# Sidebar com filtros
st.sidebar.header("🔍 Filtros")

# Filtro por Regional
regionais = ['Todos'] + sorted(df['Regional'].dropna().unique().tolist())
regional_selecionada = st.sidebar.selectbox("Regional", regionais)

# Filtro por Status Final
status_final = ['Todos'] + sorted(df['Status_Final'].dropna().unique().tolist())
status_selecionado = st.sidebar.selectbox("Status Final", status_final)

# Aplicar filtros
df_filtrado = df.copy()
if regional_selecionada != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Regional'] == regional_selecionada]
if status_selecionado != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Status_Final'] == status_selecionado]

# Funções para extrair informações de localização dos endereços
def extract_neighborhood(address):
    """Extrai o bairro do endereço completo"""
    if pd.isna(address):
        return "Não informado"
    parts = str(address).split(',')
    # Bairro geralmente está na terceira posição (índice 2)
    if len(parts) >= 3:
        bairro = parts[2].strip()
        return bairro if bairro else "Não informado"
    return "Não informado"

def extract_street_name(address):
    """Extrai o logradouro (rua/avenida) sem número do endereço"""
    if pd.isna(address):
        return "Não informado"
    parts = str(address).split(',')
    if len(parts) >= 1:
        logradouro = parts[0].strip()
        # Remover números que possam estar no final do logradouro (caso não estejam separados por vírgula)
        # Remove padrões como " 123" ou ", 123" no final, mas preserva números que fazem parte do nome
        # Exemplo: "Rua 25 de Março" mantém o "25", mas "Rua X 123" remove o "123"
        logradouro = re.sub(r'\s*,\s*\d+.*$', '', logradouro)  # Remove ", número" no final
        logradouro = re.sub(r'\s+\d+$', '', logradouro)  # Remove " número" no final (apenas se for só número)
        return logradouro if logradouro else "Não informado"
    return "Não informado"

# Aplicar extrações de localização
df_filtrado['Bairro'] = df_filtrado['Endereço'].apply(extract_neighborhood)
df_filtrado['Logradouro'] = df_filtrado['Endereço'].apply(extract_street_name)

# Função helper para criar botão de copiar tabela
def create_copy_button(df, button_label="📋 Copiar Tabela"):
    """Cria um botão para baixar a tabela como CSV (que pode ser copiado facilmente)"""
    # Converter DataFrame para CSV string
    csv_string = df.to_csv(index=False, encoding='utf-8-sig')
    return st.download_button(
        label=button_label,
        data=csv_string,
        file_name="tabela_temp.csv",
        mime="text/csv",
        key=f"copy_{hash(str(df.columns.tolist()))}_{len(df)}"
    )

# Métricas principais
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total de Solicitações", len(df_filtrado))
with col2:
    st.metric("Procedentes", len(df_filtrado[df_filtrado['Status_Final'] == 'PROCEDE']))
with col3:
    st.metric("Não Procedentes", len(df_filtrado[df_filtrado['Status_Final'] == 'NÃO PROCEDE']))
with col4:
    taxa_procedencia = (len(df_filtrado[df_filtrado['Status_Final'] == 'PROCEDE']) / len(df_filtrado) * 100) if len(df_filtrado) > 0 else 0
    st.metric("Taxa de Procedência", f"{taxa_procedencia:.1f}%")

st.markdown("---")

# Análises principais
tab1, tab2, tab3, tab4 = st.tabs(["📋 Por Tipo de Serviço", "📍 Por Localização", "🏢 Por Regional", "📈 Análises Detalhadas"])

with tab1:
    st.header("Solicitações por Tipo de Serviço")
    
    # Contagem por serviço
    servicos_count = df_filtrado['Serviço'].value_counts().reset_index()
    servicos_count.columns = ['Serviço', 'Quantidade']
    
    # Gráfico de barras
    fig_servicos = px.bar(
        servicos_count.head(15),
        x='Quantidade',
        y='Serviço',
        orientation='h',
        title="Top 15 Tipos de Serviço Mais Solicitados",
        labels={'Quantidade': 'Número de Solicitações', 'Serviço': 'Tipo de Serviço'},
        color='Quantidade',
        color_continuous_scale='Blues'
    )
    fig_servicos.update_layout(height=600, yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig_servicos, use_container_width=True)
    
    # Tabela detalhada
    st.subheader("Tabela Detalhada")
    st.dataframe(servicos_count, use_container_width=True, hide_index=True)
    
    # Análise por serviço e status
    st.subheader("Análise por Serviço e Status Final")
    servico_status = pd.crosstab(df_filtrado['Serviço'], df_filtrado['Status_Final'])
    servico_status['Total'] = servico_status.sum(axis=1)
    servico_status = servico_status.sort_values('Total', ascending=False)
    st.dataframe(servico_status, use_container_width=True)

with tab2:
    st.header("📍 Solicitações por Localização")
    
    # ========== SEÇÃO 1: TOP 20 BAIRROS ==========
    st.subheader("🏘️ Top 20 Bairros com Mais Solicitações")
    
    # Contagem por bairro
    bairros_count = df_filtrado['Bairro'].value_counts().reset_index()
    bairros_count.columns = ['Bairro', 'Total de Solicitações']
    
    # Análise detalhada por bairro
    bairros_detalhado = []
    for bairro in bairros_count.head(20)['Bairro']:
        df_bairro = df_filtrado[df_filtrado['Bairro'] == bairro]
        
        # Regional (pegar a mais comum ou todas se houver múltiplas)
        regionais_bairro = df_bairro['Regional'].value_counts()
        regional_principal = regionais_bairro.index[0] if len(regionais_bairro) > 0 else "N/A"
        if len(regionais_bairro) > 1:
            regional_str = f"{regional_principal} (+{len(regionais_bairro)-1})"
        else:
            regional_str = regional_principal
        
        # Contagem por status
        procedentes = len(df_bairro[df_bairro['Status_Final'] == 'PROCEDE'])
        nao_procedentes = len(df_bairro[df_bairro['Status_Final'] == 'NÃO PROCEDE'])
        
        # Top serviços no bairro
        top_servicos = df_bairro['Serviço'].value_counts().head(3)
        servicos_str = ", ".join([f"{s} ({c})" for s, c in top_servicos.items()])
        
        bairros_detalhado.append({
            'Regional': regional_str,
            'Bairro': bairro,
            'Total de Solicitações': len(df_bairro),
            'Procedentes': procedentes,
            'Não Procedentes': nao_procedentes,
            'Taxa Procedência (%)': round((procedentes / len(df_bairro) * 100) if len(df_bairro) > 0 else 0, 1),
            'Top 3 Serviços': servicos_str
        })
    
    df_bairros_detalhado = pd.DataFrame(bairros_detalhado)
    # Reordenar colunas para Regional ficar na frente
    col_order = ['Regional', 'Bairro', 'Total de Solicitações', 'Procedentes', 'Não Procedentes', 'Taxa Procedência (%)', 'Top 3 Serviços']
    df_bairros_detalhado = df_bairros_detalhado[col_order]
    
    col1, col2 = st.columns([4, 1])
    with col1:
        st.dataframe(df_bairros_detalhado, use_container_width=True, hide_index=True)
    with col2:
        st.write("")  # Espaço
        st.write("")  # Espaço
        create_copy_button(df_bairros_detalhado, "📋 Copiar")
    
    # Análise expandida - todos os bairros com detalhamento por serviço
    with st.expander("📊 Ver Análise Completa de Todos os Bairros"):
        st.write("**Tabela com todos os bairros e detalhamento por tipo de serviço:**")
        
        # Criar tabela cruzada: Bairro x Serviço
        bairro_servico = pd.crosstab(df_filtrado['Bairro'], df_filtrado['Serviço'])
        bairro_servico['Total'] = bairro_servico.sum(axis=1)
        bairro_servico = bairro_servico.sort_values('Total', ascending=False)
        
        st.dataframe(bairro_servico, use_container_width=True)
    
    st.markdown("---")
    
    # ========== SEÇÃO 2: TOP LOGRADOUROS (RUA/AVENIDA) ==========
    st.subheader("🛣️ Top Logradouros com Mais Solicitações")
    st.caption("Análise por nome do logradouro (rua/avenida) sem número, agrupando todas as solicitações do mesmo endereço")
    
    # Contagem por logradouro
    logradouros_count = df_filtrado['Logradouro'].value_counts().reset_index()
    logradouros_count.columns = ['Logradouro', 'Total de Solicitações']
    
    # Opção para ver top 50 ou todos
    opcao_visualizacao = st.radio(
        "Escolha a visualização:",
        ["Top 50 Logradouros", "Todos os Logradouros"],
        horizontal=True
    )
    
    if opcao_visualizacao == "Top 50 Logradouros":
        logradouros_para_exibir = logradouros_count.head(50)
    else:
        logradouros_para_exibir = logradouros_count
    
    # Análise detalhada por logradouro com detalhamento por tipo de serviço
    logradouros_detalhado = []
    for logradouro in logradouros_para_exibir['Logradouro']:
        df_logradouro = df_filtrado[df_filtrado['Logradouro'] == logradouro]
        
        # Regional (pegar a mais comum ou todas se houver múltiplas)
        regionais_logradouro = df_logradouro['Regional'].value_counts()
        regional_principal = regionais_logradouro.index[0] if len(regionais_logradouro) > 0 else "N/A"
        if len(regionais_logradouro) > 1:
            regional_str = f"{regional_principal} (+{len(regionais_logradouro)-1})"
        else:
            regional_str = regional_principal
        
        # Contagem por status
        procedentes = len(df_logradouro[df_logradouro['Status_Final'] == 'PROCEDE'])
        nao_procedentes = len(df_logradouro[df_logradouro['Status_Final'] == 'NÃO PROCEDE'])
        
        # Detalhamento por tipo de serviço
        servicos_detalhado = df_logradouro['Serviço'].value_counts()
        servicos_str = " | ".join([f"{s}: {c}" for s, c in servicos_detalhado.items()])
        
        # Bairros onde esse logradouro aparece
        bairros_logradouro = df_logradouro['Bairro'].value_counts()
        bairros_str = ", ".join([f"{b} ({c})" for b, c in bairros_logradouro.head(3).items()])
        
        logradouros_detalhado.append({
            'Regional': regional_str,
            'Logradouro': logradouro,
            'Total de Solicitações': len(df_logradouro),
            'Procedentes': procedentes,
            'Não Procedentes': nao_procedentes,
            'Taxa Procedência (%)': round((procedentes / len(df_logradouro) * 100) if len(df_logradouro) > 0 else 0, 1),
            'Detalhamento por Serviço': servicos_str,
            'Bairros (Top 3)': bairros_str
        })
    
    df_logradouros_detalhado = pd.DataFrame(logradouros_detalhado)
    # Reordenar colunas para Regional ficar na frente
    col_order = ['Regional', 'Logradouro', 'Total de Solicitações', 'Procedentes', 'Não Procedentes', 'Taxa Procedência (%)', 'Detalhamento por Serviço', 'Bairros (Top 3)']
    df_logradouros_detalhado = df_logradouros_detalhado[col_order]
    
    col1, col2 = st.columns([4, 1])
    with col1:
        st.dataframe(df_logradouros_detalhado, use_container_width=True, hide_index=True)
    with col2:
        st.write("")  # Espaço
        st.write("")  # Espaço
        create_copy_button(df_logradouros_detalhado, "📋 Copiar")
    
    # Análise expandida - tabela cruzada Logradouro x Serviço
    with st.expander("📋 Ver Tabela Cruzada: Logradouro x Tipo de Serviço"):
        st.write("**Tabela cruzada mostrando quantidade de solicitações por logradouro e tipo de serviço:**")
        
        logradouro_servico = pd.crosstab(df_filtrado['Logradouro'], df_filtrado['Serviço'])
        logradouro_servico['Total'] = logradouro_servico.sum(axis=1)
        logradouro_servico = logradouro_servico.sort_values('Total', ascending=False)
        
        st.dataframe(logradouro_servico.head(100), use_container_width=True)
    
    st.markdown("---")
    
    # ========== SEÇÃO 3: TOP ENDEREÇOS EXATOS (COM NUMERAÇÃO) ==========
    st.subheader("📍 Top 50 Endereços Exatos com Mais Solicitações")
    st.caption("Análise por endereço completo com numeração")
    
    # Contagem por endereço exato
    enderecos_exatos_count = df_filtrado['Endereço'].value_counts().head(50).reset_index()
    enderecos_exatos_count.columns = ['Endereço', 'Total de Solicitações']
    
    # Análise detalhada por endereço exato
    enderecos_exatos_detalhado = []
    for endereco in enderecos_exatos_count['Endereço']:
        df_endereco = df_filtrado[df_filtrado['Endereço'] == endereco]
        
        # Regional
        regional_endereco = df_endereco['Regional'].iloc[0] if len(df_endereco) > 0 else "N/A"
        
        # Bairro
        bairro_endereco = df_endereco['Bairro'].iloc[0] if len(df_endereco) > 0 else "N/A"
        
        # Contagem por status
        procedentes = len(df_endereco[df_endereco['Status_Final'] == 'PROCEDE'])
        nao_procedentes = len(df_endereco[df_endereco['Status_Final'] == 'NÃO PROCEDE'])
        
        # Detalhamento por tipo de serviço
        servicos_detalhado = df_endereco['Serviço'].value_counts()
        servicos_str = " | ".join([f"{s}: {c}" for s, c in servicos_detalhado.items()])
        
        enderecos_exatos_detalhado.append({
            'Regional': regional_endereco,
            'Endereço': endereco,
            'Bairro': bairro_endereco,
            'Total de Solicitações': len(df_endereco),
            'Procedentes': procedentes,
            'Não Procedentes': nao_procedentes,
            'Taxa Procedência (%)': round((procedentes / len(df_endereco) * 100) if len(df_endereco) > 0 else 0, 1),
            'Detalhamento por Serviço': servicos_str
        })
    
    df_enderecos_exatos_detalhado = pd.DataFrame(enderecos_exatos_detalhado)
    # Reordenar colunas para Regional ficar na frente
    col_order = ['Regional', 'Endereço', 'Bairro', 'Total de Solicitações', 'Procedentes', 'Não Procedentes', 'Taxa Procedência (%)', 'Detalhamento por Serviço']
    df_enderecos_exatos_detalhado = df_enderecos_exatos_detalhado[col_order]
    
    col1, col2 = st.columns([4, 1])
    with col1:
        st.dataframe(df_enderecos_exatos_detalhado, use_container_width=True, hide_index=True)
    with col2:
        st.write("")  # Espaço
        st.write("")  # Espaço
        create_copy_button(df_enderecos_exatos_detalhado, "📋 Copiar")
    
    st.markdown("---")
    
    # ========== SEÇÃO 4: FILTRO POR SERVIÇO ==========
    st.subheader("🔍 Análise por Tipo de Serviço")
    servico_selecionado = st.selectbox(
        "Selecione um tipo de serviço para ver detalhamento por localização:",
        ['Todos'] + sorted(df_filtrado['Serviço'].dropna().unique().tolist())
    )
    
    if servico_selecionado != 'Todos':
        df_servico = df_filtrado[df_filtrado['Serviço'] == servico_selecionado]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Top Bairros para: {servico_selecionado}**")
            # Adicionar Regional aos bairros
            bairros_servico_list = []
            for bairro in df_servico['Bairro'].value_counts().head(20).index:
                df_bairro_servico = df_servico[df_servico['Bairro'] == bairro]
                regional_bairro = df_bairro_servico['Regional'].value_counts().index[0] if len(df_bairro_servico) > 0 else "N/A"
                bairros_servico_list.append({
                    'Regional': regional_bairro,
                    'Bairro': bairro,
                    'Quantidade': len(df_bairro_servico)
                })
            bairros_servico = pd.DataFrame(bairros_servico_list)
            st.dataframe(bairros_servico, use_container_width=True, hide_index=True)
        
        with col2:
            st.write(f"**Top Logradouros para: {servico_selecionado}**")
            # Adicionar Regional aos logradouros
            logradouros_servico_list = []
            for logradouro in df_servico['Logradouro'].value_counts().head(20).index:
                df_logradouro_servico = df_servico[df_servico['Logradouro'] == logradouro]
                regional_logradouro = df_logradouro_servico['Regional'].value_counts().index[0] if len(df_logradouro_servico) > 0 else "N/A"
                logradouros_servico_list.append({
                    'Regional': regional_logradouro,
                    'Logradouro': logradouro,
                    'Quantidade': len(df_logradouro_servico)
                })
            logradouros_servico = pd.DataFrame(logradouros_servico_list)
            st.dataframe(logradouros_servico, use_container_width=True, hide_index=True)

with tab3:
    st.header("Análise por Regional")
    
    # Contagem por regional
    regional_count = df_filtrado['Regional'].value_counts().reset_index()
    regional_count.columns = ['Regional', 'Quantidade']
    
    # Gráfico de pizza
    fig_pizza = px.pie(
        regional_count,
        values='Quantidade',
        names='Regional',
        title="Distribuição de Solicitações por Regional"
    )
    st.plotly_chart(fig_pizza, use_container_width=True)
    
    # Gráfico de barras
    fig_regional = px.bar(
        regional_count,
        x='Regional',
        y='Quantidade',
        title="Solicitações por Regional",
        labels={'Quantidade': 'Número de Solicitações', 'Regional': 'Regional'},
        color='Quantidade',
        color_continuous_scale='Purples'
    )
    st.plotly_chart(fig_regional, use_container_width=True)
    
    # Análise cruzada: Regional x Serviço
    st.subheader("Análise Cruzada: Regional x Tipo de Serviço")
    regional_servico = pd.crosstab(df_filtrado['Regional'], df_filtrado['Serviço'])
    st.dataframe(regional_servico, use_container_width=True)
    
    # Heatmap
    fig_heatmap = px.imshow(
        regional_servico,
        labels=dict(x="Tipo de Serviço", y="Regional", color="Quantidade"),
        title="Mapa de Calor: Regional x Tipo de Serviço",
        aspect="auto"
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

with tab4:
    st.header("Análises Detalhadas")
    
    # Análise temporal
    st.subheader("Análise Temporal")
    
    # Converter datas
    try:
        df_filtrado['Data_Sincronização'] = pd.to_datetime(df_filtrado['Data_Sincronização'], format='%d/%m/%Y %H:%M', errors='coerce')
        df_filtrado['Data_Final'] = pd.to_datetime(df_filtrado['Data_Final'], format='%d/%m/%Y %H:%M', errors='coerce')
        
        # Solicitações por dia
        df_filtrado['Dia'] = df_filtrado['Data_Sincronização'].dt.date
        solicitacoes_dia = df_filtrado.groupby('Dia').size().reset_index()
        solicitacoes_dia.columns = ['Dia', 'Quantidade']
        
        fig_temporal = px.line(
            solicitacoes_dia,
            x='Dia',
            y='Quantidade',
            title="Evolução de Solicitações ao Longo do Mês",
            markers=True
        )
        fig_temporal.update_layout(xaxis_title="Data", yaxis_title="Número de Solicitações")
        st.plotly_chart(fig_temporal, use_container_width=True)
        
        # Tempo médio de resolução
        df_filtrado['Tempo_Resolucao'] = (df_filtrado['Data_Final'] - df_filtrado['Data_Sincronização']).dt.days
        tempo_medio = df_filtrado.groupby('Serviço')['Tempo_Resolucao'].mean().reset_index()
        tempo_medio.columns = ['Serviço', 'Tempo Médio (dias)']
        tempo_medio = tempo_medio.sort_values('Tempo Médio (dias)', ascending=False)
        
        st.subheader("Tempo Médio de Resolução por Tipo de Serviço")
        fig_tempo = px.bar(
            tempo_medio.head(15),
            x='Tempo Médio (dias)',
            y='Serviço',
            orientation='h',
            title="Tempo Médio de Resolução (em dias)",
            labels={'Tempo Médio (dias)': 'Dias', 'Serviço': 'Tipo de Serviço'},
            color='Tempo Médio (dias)',
            color_continuous_scale='Oranges'
        )
        fig_tempo.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig_tempo, use_container_width=True)
        
    except Exception as e:
        st.warning(f"Não foi possível processar as datas: {str(e)}")
    
    # Exportar dados
    st.subheader("Exportar Dados")
    
    # Função para criar arquivo XLSX em memória
    def create_excel_file(df):
        """Cria um arquivo Excel em memória a partir de um DataFrame"""
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Dados')
        output.seek(0)
        return output.getvalue()
    
    if st.button("Baixar Dados Filtrados (XLSX)"):
        excel_data = create_excel_file(df_filtrado)
        st.download_button(
            label="Download XLSX",
            data=excel_data,
            file_name=f"dados_filtrados_{regional_selecionada}_{status_selecionado}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# Rodapé
st.markdown("---")
st.markdown("**Dashboard criado para análise de dados do FLIP SAC - Novembro 2025**")


