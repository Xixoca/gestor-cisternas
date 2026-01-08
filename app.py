import streamlit as st
import pandas as pd
import math
from datetime import date

# --- 1. CONFIGURAÇÃO DA PÁGINA (Deve ser o primeiro comando) ---
st.set_page_config(
    page_title="CisternaPro - Gestão Integrada", 
    layout="wide", 
    page_icon="🏗️",
    initial_sidebar_state="expanded"
)

# --- 2. ESTILIZAÇÃO CSS (Design Profissional) ---
st.markdown("""
<style>
    .main-header { font-size:30px !important; color: #1E88E5; font-weight: bold; }
    .sub-header { font-size:20px !important; font-weight: bold; color: #424242; }
    .money-pos { color: #2E7D32; font-weight: bold; font-size: 22px; }
    .money-neg { color: #C62828; font-weight: bold; font-size: 22px; }
    .highlight-card { background-color: #f0f2f6; padding: 15px; border-radius: 8px; border-left: 5px solid #1E88E5; }
    .formal-text { background-color: #e8f5e9; padding: 20px; border-radius: 5px; font-family: 'Courier New', monospace; font-size: 14px; border: 1px solid #c8e6c9; }
</style>
""", unsafe_allow_html=True)

# --- 3. INICIALIZAÇÃO DE VARIÁVEIS (Memória do Sistema) ---
if 'custo_total_obra' not in st.session_state: st.session_state.custo_total_obra = 0.0
if 'valor_contrato' not in st.session_state: st.session_state.valor_contrato = 0.0
if 'materiais' not in st.session_state: st.session_state.materiais = {}

# --- 4. TÍTULO E CABEÇALHO ---
st.markdown('<p class="main-header">🏗️ CisternaPro Enterprise</p>', unsafe_allow_html=True)
st.markdown("Sistema Integrado de Engenharia, Custos e Gestão de Obras Públicas.")
st.divider()

# --- 5. ESTRUTURA DE NAVEGAÇÃO (ABAS) ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📐 1. Engenharia & Quantitativos", 
    "💰 2. Análise de Lucro", 
    "🛒 3. Lista de Compras", 
    "📊 4. Medições (Recebimento)",
    "📝 5. Diário de Obra (IA)"
])

# ==============================================================================
# ABA 1: ENGENHARIA (Cálculos Físicos)
# ==============================================================================
with tab1:
    st.markdown('<p class="sub-header">Definição Técnica da Cisterna</p>', unsafe_allow_html=True)
    
    col_input, col_result = st.columns([1, 2])
    
    with col_input:
        with st.container(border=True):
            tipo = st.radio("Formato Geométrico:", ["Cilíndrica (Anéis)", "Retangular (Alvenaria)"])
            
            if tipo == "Cilíndrica (Anéis)":
                raio = st.number_input("Raio (m)", 1.0, 10.0, 2.0, step=0.1)
                altura = st.number_input("Profundidade (m)", 1.0, 10.0, 3.0, step=0.1)
                volume = math.pi * (raio**2) * altura
                area_paredes = 2 * math.pi * raio * altura
                area_piso = math.pi * (raio**2)
            else:
                comp = st.number_input("Comprimento (m)", 1.0, 20.0, 4.0, step=0.5)
                larg = st.number_input("Largura (m)", 1.0, 20.0, 3.0, step=0.5)
                prof = st.number_input("Profundidade (m)", 1.0, 10.0, 2.5, step=0.5)
                volume = comp * larg * prof
                area_paredes = (2 * comp * prof) + (2 * larg * prof)
                area_piso = comp * larg
            
            st.markdown("---")
            perda = st.slider("Margem de Segurança (Perda/Quebra) %", 0, 20, 10) / 100

    # MOTOR DE CÁLCULO
    fator = 1 + perda
    vol_concreto_piso = area_piso * 0.10 # 10cm de espessura
    
    # Traços e Consumos Estimados
    cimento_sacos = ((vol_concreto_piso * 7) + (area_paredes * 0.025 * 5)) * fator
    areia_m3 = ((vol_concreto_piso * 0.7) + (area_paredes * 0.025 * 1.1)) * fator
    tijolos = (area_paredes * 25) * fator
    ferro_kg = (volume * 14) * fator 
    
    # Salvar para usar na Aba 3
    st.session_state.materiais = {
        "cimento": math.ceil(cimento_sacos),
        "areia": areia_m3,
        "tijolos": math.ceil(tijolos),
        "ferro": ferro_kg
    }

    with col_result:
        st.info(f"💧 Capacidade de Armazenamento: **{volume:.2f} m³** ({volume*1000:,.0f} Litros)")
        
        c1, c2 = st.columns(2)
        c3, c4 = st.columns(2)
        
        c1.metric("Cimento (50kg)", f"{math.ceil(cimento_sacos)} sacos")
        c2.metric("Tijolos/Blocos", f"{math.ceil(tijolos)} unid.")
        c3.metric("Areia Média", f"{areia_m3:.1f} m³")
        c4.metric("Ferro/Aço", f"{ferro_kg:.1f} kg")

# ==============================================================================
# ABA 2: PRECIFICAÇÃO (Financeiro)
# ==============================================================================
with tab2:
    st.markdown('<p class="sub-header">Análise Financeira e Lucratividade</p>', unsafe_allow_html=True)
    
    c_custos, c_venda = st.columns(2)
    
    with c_custos:
        with st.container(border=True):
            st.caption("CUSTOS UNITÁRIOS (INSUMOS)")
            pc = st.number_input("Preço Saco Cimento (R$)", value=35.00)
            pt = st.number_input("Preço Milheiro Tijolo (R$)", value=1100.00) / 1000
            pa = st.number_input("Preço m³ Areia (R$)", value=120.00)
            pf = st.number_input("Preço kg Ferro (R$)", value=9.00)
            
            st.caption("MÃO DE OBRA")
            dias_obra = st.number_input("Dias Estimados de Obra", value=15)
            custo_diaria = st.number_input("Valor Diária Equipe (R$)", value=350.00)
            
            # Cálculo dos Custos
            custo_mat = (st.session_state.materiais['cimento']*pc) + \
                        (st.session_state.materiais['tijolos']*pt) + \
                        (st.session_state.materiais['areia']*pa) + \
                        (st.session_state.materiais['ferro']*pf)
            
            custo_mo = dias_obra * custo_diaria
            st.session_state.custo_total_obra = custo_mat + custo_mo
            
            st.markdown(f"""
            <div class="highlight-card">
            <b>Custo Material:</b> R$ {custo_mat:,.2f}<br>
            <b>Custo Mão de Obra:</b> R$ {custo_mo:,.2f}<br>
            <hr>
            <b style="font-size:18px">TOTAL CUSTO: R$ {st.session_state.custo_total_obra:,.2f}</b>
            </div>
            """, unsafe_allow_html=True)
    
    with c_venda:
        with st.container(border=True):
            st.caption("VENDA E RESULTADO")
            valor_venda = st.number_input("Valor do Contrato (Prefeitura) R$", value=st.session_state.custo_total_obra * 1.5)
            st.session_state.valor_contrato = valor_venda
            
            imposto_pct = st.slider("Impostos (Simples/ISS) %", 0, 25, 6)
            valor_imposto = valor_venda * (imposto_pct/100)
            
            lucro_liquido = valor_venda - st.session_state.custo_total_obra - valor_imposto
            margem = (lucro_liquido / valor_venda) * 100 if valor_venda > 0 else 0
            
            st.divider()
            
            if lucro_liquido > 0:
                st.markdown(f'<p class="money-pos">Lucro Líquido: R$ {lucro_liquido:,.2f}</p>', unsafe_allow_html=True)
                st.progress(min(int(margem), 100))
                st.write(f"Margem Real: **{margem:.1f}%**")
            else:
                st.markdown(f'<p class="money-neg">PREJUÍZO: R$ {lucro_liquido:,.2f}</p>', unsafe_allow_html=True)
                st.error("Atenção! Revise seus custos ou o valor do contrato.")

# ==============================================================================
# ABA 3: COMPRAS (Logística)
# ==============================================================================
with tab3:
    st.markdown('<p class="sub-header">Gerador de Pedido (WhatsApp)</p>', unsafe_allow_html=True)
    
    texto_zap = f"""
    *OLÁ, GOSTARIA DE COTAR O SEGUINTE PEDIDO:*
    -------------------------------------------
    🏗️ *Obra:* Cisterna Municipal
    
    📦 *MATERIAIS:*
    - Cimento: {st.session_state.materiais.get('cimento', 0)} sacos
    - Tijolos/Blocos: {st.session_state.materiais.get('tijolos', 0)} unidades
    - Areia: {st.session_state.materiais.get('areia', 0):.1f} metros cúbicos
    - Ferro/Aço: {st.session_state.materiais.get('ferro', 0):.1f} kg
    
    📅 *ENTREGA:*
    Favor informar prazo e valor do frete para [LOCAL DA OBRA].
    """
    
    col_text, col_info = st.columns([2, 1])
    with col_text:
        st.text_area("Copie o texto abaixo:", value=texto_zap, height=300)
    with col_info:
        st.info("💡 **Dica:** Sempre arredonde os pedidos para cima para garantir desconto no frete e evitar paradas na obra.")

# ==============================================================================
# ABA 4: MEDIÇÕES (Fluxo de Caixa)
# ==============================================================================
with tab4:
    st.markdown('<p class="sub-header">Cronograma Físico-Financeiro</p>', unsafe_allow_html=True)
    st.markdown("Marque as etapas finalizadas para calcular o valor da Nota Fiscal.")
    
    col_etapas, col_fluxo = st.columns([1, 1])
    
    with col_etapas:
        p1 = st.checkbox("1. Instalação e Escavação (15%)")
        p2 = st.checkbox("2. Fundação e Piso (25%)")
        p3 = st.checkbox("3. Estrutura/Paredes (35%)")
        p4 = st.checkbox("4. Laje, Reboco e Acabamento (25%)")
        
        progresso = (15 if p1 else 0) + (25 if p2 else 0) + (35 if p3 else 0) + (25 if p4 else 0)
        st.write(f"**Status da Obra:** {progresso}% Concluído")
        st.progress(progresso)

    with col_fluxo:
        valor_medicao = st.session_state.valor_contrato * (progresso / 100)
        custo_realizado = st.session_state.custo_total_obra * (progresso / 100)
        
        st.metric("Valor Acumulado a Receber (Faturamento)", f"R$ {valor_medicao:,.2f}")
        
        st.markdown("### ⚠️ Capital de Giro Necessário")
        if progresso < 100:
            st.warning(f"Você já investiu aproximadamente **R$ {custo_realizado:,.2f}** nesta obra. Este é o valor que deve estar disponível no seu caixa enquanto a prefeitura não paga.")
        else:
            st.success("Obra 100% concluída. Parabéns!")

# ==============================================================================
# ABA 5: DIÁRIO DE OBRAS (IA)
# ==============================================================================
with tab5:
    st.markdown('<p class="sub-header">Escudo Contra Multas (IA)</p>', unsafe_allow_html=True)
    st.markdown("Transforme relatos informais em documentação técnica.")

    c_inputs, c_outputs = st.columns([1, 1])
    
    with c_inputs:
        data_diario = st.date_input("Data do Relato", date.today())
        clima = st.selectbox("Condição Climática", ["Sol / Bom", "Nublado", "Chuva Leve", "Chuva Intensa / Tempestade"])
        texto_informal = st.text_area("O que aconteceu na obra? (Fale normal)", placeholder="Ex: Choveu muito e o caminhão atolou.", height=150)
        
        gerar = st.button("✨ Processar com IA e Gerar Relatório")

    with c_outputs:
        if gerar and texto_informal:
            # Lógica Simbólica de IA para Formalização
            texto_formal = ""
            atraso = False
            
            # Detecção de Chuva
            if any(x in texto_informal.lower() for x in ["chuva", "choveu", "água", "tempo ruim"]):
                texto_formal += "Registra-se a ocorrência de instabilidade climática com precipitação pluviométrica, comprometendo a execução de serviços externos e a trafegabilidade no canteiro de obras. "
                atraso = True
            
            # Detecção de Maquinário
            if any(x in texto_informal.lower() for x in ["caminhão", "trator", "máquina", "quebrou", "peça"]):
                texto_formal += "Houve intercorrência técnica relacionada ao maquinário essencial, exigindo manutenção corretiva não programada. "
                atraso = True
            
            # Detecção de Material
            if any(x in texto_informal.lower() for x in ["falta", "material", "cimento", "não chegou", "atrasou"]):
                texto_formal += "Verificou-se desabastecimento momentâneo de insumos na cadeia de suprimentos local, impactando o fluxo contínuo das atividades. "
                atraso = True
                
            # Genérico se não detectou nada
            if texto_formal == "":
                texto_formal = f"Execução das atividades conforme o planejamento, com a seguinte observação de campo: {texto_informal}. "

            # Conclusão
            if atraso or "Tempestade" in clima:
                conclusao = "SOLICITAÇÃO: Requer-se que este dia seja desconsiderado da contagem de prazo contratual (Prazo em Suspenso) devido a motivos de força maior."
                status = "PARALISADO / IMPRODUTIVO"
            else:
                conclusao = "CONCLUSÃO: O cronograma físico segue seu curso normal."
                status = "NORMAL / EM ANDAMENTO"

            st.markdown(f"""
            <div class="formal-text">
            <b>RELATÓRIO DIÁRIO DE OBRA (RDO)</b><br>
            DATA: {data_diario.strftime('%d/%m/%Y')} | CLIMA: {clima}<br>
            STATUS: <b>{status}</b><br>
            <hr>
            <b>DESCRIÇÃO TÉCNICA:</b><br>
            {texto_formal}<br><br>
            <b>{conclusao}</b>
            </div>
            """, unsafe_allow_html=True)
            st.success("Texto pronto para envio!")