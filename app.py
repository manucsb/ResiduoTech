import sqlite3
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ResíduoTech - Classificação de Resíduos",
    page_icon="♻️",
    layout="wide",
)

DB_PATH = "residuotech.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS residuos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_item TEXT NOT NULL,
            descricao TEXT,
            categoria TEXT NOT NULL,
            cor_coleta TEXT NOT NULL,
            estado_conservacao TEXT NOT NULL,
            origem TEXT NOT NULL,
            peso_kg REAL NOT NULL,
            status_reciclagem TEXT NOT NULL,
            orientacao_segregacao TEXT NOT NULL,
            possibilidades_reciclagem TEXT NOT NULL,
            dado_ficticio INTEGER NOT NULL DEFAULT 1,
            data_registro TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def classificar_residuo(nome_item: str, material_informado: str, estado: str):
    texto = f"{nome_item} {material_informado}".lower()

    # Regras de identificação por palavras-chave ou seleção explícita
    if material_informado != "Identificar automaticamente":
        categoria = material_informado
    elif any(p in texto for p in ["pilha", "bateria", "celular", "cabo", "placa", "fone", "notebook", "eletronico"]):
        categoria = "Eletrônico (E-lixo)"
    elif any(p in texto for p in ["garrafa pet", "plastico", "sacola", "pote", "embalagem", "isopor", "copo descartavel"]):
        categoria = "Plástico"
    elif any(p in texto for p in ["papel", "papelao", "caixa", "jornal", "revista", "caderno", "folha"]):
        categoria = "Papel / Papelão"
    elif any(p in texto for p in ["vidro", "garrafa de vidro", "pote de vidro", "frasco", "caco"]):
        categoria = "Vidro"
    elif any(p in texto for p in ["lata", "aluminio", "ferro", "metal", "aco", "tampa metalica"]):
        categoria = "Metal"
    elif any(p in texto for p in ["resto de comida", "casca", "fruta", "organico", "borra de cafe", "folha seca"]):
        categoria = "Orgânico"
    elif any(p in texto for p in ["seringa", "remedio", "tinta", "solvente", "lampada", "oleo"]):
        categoria = "Perigoso / Especial"
    else:
        categoria = "Rejeito Não Reciclável"

    base_conhecimento = {
        "Plástico": {
            "cor": "Vermelho",
            "segregacao": "Esvaziar completamente o conteúdo, passar água de reuso para remover resíduos orgânicos, retirar tampas de materiais diferentes quando possível e amassar para reduzir volume.",
            "reciclagem": "Transformação em fibras têxteis (poliéster), novas embalagens não alimentícias, vassouras, baldes, tubos e madeira plástica.",
        },
        "Papel / Papelão": {
            "cor": "Azul",
            "segregacao": "Manter seco e limpo. Desmontar caixas de papelão para otimizar espaço. Remover fitas adesivas largas, grampos metálicos e espirais plásticos.",
            "reciclagem": "Produção de papel reciclado, caixas de papelão ondulado, embalagens de ovos, tubetes e papel toalha.",
        },
        "Vidro": {
            "cor": "Verde",
            "segregacao": "Lavar levemente para retirar restos de líquidos ou alimentos. Se estiver quebrado, embrulhar em jornal ou papelão grosso e identificar como 'Vidro Quebrado' para proteger coletores.",
            "reciclagem": "100% reciclável em ciclo fechado: fabricação de novas garrafas, potes, frascos e fibra de vidro sem perda de qualidade.",
        },
        "Metal": {
            "cor": "Amarelo",
            "segregacao": "Retirar restos de alimentos ou líquidos. Amassar latas de alumínio e dobrar tampas metálicas para dentro de latas de conserva para evitar cortes.",
            "reciclagem": "Fundição para produção de novas latas de alumínio, peças automotivas, ferragens, vergalhões e embalagens metálicas.",
        },
        "Orgânico": {
            "cor": "Marrom",
            "segregacao": "Separar de qualquer embalagem plástica, metálica ou de vidro. Evitar misturar óleos saturados ou fezes de animais domésticos na composteira comum.",
            "reciclagem": "Compostagem doméstica ou industrial para produção de húmus, adubo orgânico e geração de biogás.",
        },
        "Eletrônico (E-lixo)": {
            "cor": "Laranja / Ponto Específico",
            "segregacao": "Não descartar no lixo comum. Remover pilhas/baterias removíveis, proteger contatos metálicos com fita isolante e armazenar em local seco.",
            "reciclagem": "Logística reversa e manufatura reversa para recuperação de cobre, ouro, prata, alumínio e polímeros técnicos.",
        },
        "Perigoso / Especial": {
            "cor": "Laranja / Branco (Saúde)",
            "segregacao": "Manter na embalagem original bem fechada, sem misturar com outros resíduos. Encaminhar exclusivamente a farmácias, ecopontos ou postos autorizados.",
            "reciclagem": "Tratamento físico-químico especializado, descontaminação (lâmpadas) ou coprocessamento seguro.",
        },
        "Rejeito Não Reciclável": {
            "cor": "Cinza",
            "segregacao": "Acondicionar em saco resistente bem fechado para evitar vazamentos e odores na coleta convencional.",
            "reciclagem": "Sem viabilidade técnica atual de reciclagem; encaminhamento para aterro sanitário licenciado ou recuperação energética.",
        },
    }

    info = base_conhecimento[categoria]

    # Avaliação de reciclabilidade conforme estado de conservação
    if categoria in ["Perigoso / Especial", "Rejeito Não Reciclável"]:
        status = "Não Reciclável (Destinação Especial/Rejeito)"
    elif estado == "Limpo e seco":
        status = "Reciclável (Alta Viabilidade)"
    elif estado == "Com resíduos leves (lavável)":
        status = "Reciclável após Higienização"
    else:  # Contaminado / engordurado / misturado
        if categoria == "Papel / Papelão":
            status = "Inviável para Reciclagem (Papel Engordurado/Contaminado -> Rejeito)"
        elif categoria == "Orgânico":
            status = "Aproveitável via Compostagem"
        else:
            status = "Reciclabilidade Condicionada à Descontaminação"

    return {
        "categoria": categoria,
        "cor_coleta": info["cor"],
        "status_reciclagem": status,
        "orientacao_segregacao": info["segregacao"],
        "possibilidades_reciclagem": info["reciclagem"],
    }


def inserir_residuo(dados: dict):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO residuos (
            nome_item, descricao, categoria, cor_coleta, estado_conservacao,
            origem, peso_kg, status_reciclagem, orientacao_segregacao,
            possibilidades_reciclagem, dado_ficticio, data_registro
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            dados["nome_item"],
            dados["descricao"],
            dados["categoria"],
            dados["cor_coleta"],
            dados["estado_conservacao"],
            dados["origem"],
            dados["peso_kg"],
            dados["status_reciclagem"],
            dados["orientacao_segregacao"],
            dados["possibilidades_reciclagem"],
            1 if dados["dado_ficticio"] else 0,
            datetime.now().strftime("%d/%m/%Y %H:%M"),
        ),
    )
    conn.commit()
    conn.close()


def carregar_residuos() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM residuos ORDER BY id DESC", conn)
    conn.close()
    return df


def popular_dados_ficticios():
    exemplos = [
        ("Garrafa PET 2L", "Garrafa de refrigerante transparente sem líquido", "Identificar automaticamente", "Limpo e seco", "Residencial", 0.05),
        ("Caixa de pizza engordurada", "Papelão com manchas de óleo e queijo", "Papel / Papelão", "Contaminado / Engordurado", "Residencial", 0.25),
        ("Lata de alumínio", "Lata de bebida amassada", "Identificar automaticamente", "Com resíduos leves (lavável)", "Comercial", 0.02),
        ("Cabo USB danificado", "Cabo de carregamento com fio exposto", "Identificar automaticamente", "Limpo e seco", "Institucional / Escritório", 0.08),
        ("Cascas de frutas e borra de café", "Resíduos de preparo de refeição", "Identificar automaticamente", "Contaminado / Engordurado", "Residencial", 0.60),
    ]
    for nome, desc, mat, estado, origem, peso in exemplos:
        res = classificar_residuo(nome, mat, estado)
        inserir_residuo(
            {
                "nome_item": nome,
                "descricao": desc,
                "categoria": res["categoria"],
                "cor_coleta": res["cor_coleta"],
                "estado_conservacao": estado,
                "origem": origem,
                "peso_kg": peso,
                "status_reciclagem": res["status_reciclagem"],
                "orientacao_segregacao": res["orientacao_segregacao"],
                "possibilidades_reciclagem": res["possibilidades_reciclagem"],
                "dado_ficticio": True,
            }
        )


def excluir_residuo(residuo_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM residuos WHERE id = ?", (residuo_id,))
    conn.commit()
    conn.close()


init_db()

st.title("♻️ ResíduoTech — Sistema de Identificação e Classificação de Resíduos")
st.caption("MVP Funcional | Desenvolvido por Manuela Giovanna dos Santos Silva")

aba1, aba2, aba3 = st.tabs(
    [
        "1. Cadastro e Classificação",
        "2. Base de Resíduos e Segregação",
        "3. Guia Rápido de Reciclagem",
    ]
)

with aba1:
    st.subheader("Cadastrar e Classificar Resíduo Sólido")
    with st.form("form_residuo", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nome_item = st.text_input("Nome do resíduo *", placeholder="Ex.: Garrafa PET, Caixa de papelão, Pilha AA...")
            material_informado = st.selectbox(
                "Material (ou deixe automático)",
                [
                    "Identificar automaticamente",
                    "Plástico",
                    "Papel / Papelão",
                    "Vidro",
                    "Metal",
                    "Orgânico",
                    "Eletrônico (E-lixo)",
                    "Perigoso / Especial",
                    "Rejeito Não Reciclável",
                ],
            )
            estado = st.selectbox(
                "Estado de conservação *",
                [
                    "Limpo e seco",
                    "Com resíduos leves (lavável)",
                    "Contaminado / Engordurado",
                ],
            )
        with col2:
            origem = st.selectbox("Origem do resíduo", ["Residencial", "Comercial", "Institucional / Escritório", "Industrial"])
            peso_kg = st.number_input("Peso estimado (kg)", min_value=0.01, max_value=1000.0, value=0.10, step=0.05)
            dado_ficticio = st.checkbox("Marcar como dado fictício para teste/demonstração", value=True)

        descricao = st.text_area("Observações adicionais", placeholder="Detalhes sobre composição, embalagem mista ou estado físico...")
        submitted = st.form_submit_button("Classificar e Salvar Resíduo")

    if submitted:
        if not nome_item.strip():
            st.error("Informe o nome do resíduo antes de salvar.")
        else:
            resultado = classificar_residuo(nome_item, material_informado, estado)
            inserir_residuo(
                {
                    "nome_item": nome_item.strip(),
                    "descricao": descricao.strip(),
                    "categoria": resultado["categoria"],
                    "cor_coleta": resultado["cor_coleta"],
                    "estado_conservacao": estado,
                    "origem": origem,
                    "peso_kg": peso_kg,
                    "status_reciclagem": resultado["status_reciclagem"],
                    "orientacao_segregacao": resultado["orientacao_segregacao"],
                    "possibilidades_reciclagem": resultado["possibilidades_reciclagem"],
                    "dado_ficticio": dado_ficticio,
                }
            )
            st.success(f"Resíduo **{nome_item}** classificado como **{resultado['categoria']}** e salvo com sucesso!")
            c1, c2 = st.columns(2)
            c1.info(f"**Coleta Seletiva (Cor):** {resultado['cor_coleta']}\n\n**Diagnóstico:** {resultado['status_reciclagem']}")
            c2.warning(f"**Orientação de Segregação:** {resultado['orientacao_segregacao']}")
            st.write(f"**Possibilidades de Reciclagem:** {resultado['possibilidades_reciclagem']}")

with aba2:
    st.subheader("Resíduos Cadastrados e Diagnóstico")
    df = carregar_residuos()

    col_btn1, col_btn2 = st.columns([1, 4])
    with col_btn1:
        if st.button("Carregar 5 Exemplos Fictícios"):
            popular_dados_ficticios()
            st.rerun()

    if df.empty:
        st.info("Nenhum resíduo cadastrado ainda. Cadastre um item na primeira aba ou carregue os exemplos fictícios.")
    else:
        m1, m2, m3 = st.columns(3)
        m1.metric("Total de Registros", len(df))
        m2.metric("Peso Total Registrado (kg)", f"{df['peso_kg'].sum():.2f} kg")
        m3.metric("Registros Fictícios (Teste)", int(df["dado_ficticio"].sum()))

        filtro_cat = st.multiselect("Filtrar por Categoria", options=df["categoria"].unique(), default=list(df["categoria"].unique()))
        df_filtrado = df[df["categoria"].isin(filtro_cat)].copy()
        df_filtrado["Tipo de Dado"] = df_filtrado["dado_ficticio"].apply(lambda x: "FICTÍCIO (TESTE)" if x == 1 else "REAL")

        st.dataframe(
            df_filtrado[
                [
                    "id",
                    "nome_item",
                    "categoria",
                    "cor_coleta",
                    "estado_conservacao",
                    "status_reciclagem",
                    "peso_kg",
                    "Tipo de Dado",
                    "data_registro",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("### Detalhes de Segregação e Reciclagem por Item")
        item_selecionado = st.selectbox(
            "Selecione um registro para visualizar instruções completas ou excluir:",
            options=df_filtrado["id"].tolist(),
            format_func=lambda i: f"#{i} - {df_filtrado[df_filtrado['id'] == i]['nome_item'].values[0]} ({df_filtrado[df_filtrado['id'] == i]['categoria'].values[0]})",
        )
        registro = df_filtrado[df_filtrado["id"] == item_selecionado].iloc[0]
        st.write(f"**Item:** {registro['nome_item']} | **Origem:** {registro['origem']} | **Tag:** {registro['Tipo de Dado']}")
        st.info(f"**Orientação de Segregação:** {registro['orientacao_segregacao']}")
        st.success(f"**Possibilidades de Reciclagem:** {registro['possibilidades_reciclagem']}")

        if st.button("Excluir Registro Selecionado"):
            excluir_residuo(int(item_selecionado))
            st.rerun()

with aba3:
    st.subheader("Tabela de Referência — Segregação e Reciclabilidade")
    guia = pd.DataFrame(
        [
            {"Categoria": "Plástico", "Cor CONAMA": "Vermelho", "Preparo Obrigatório": "Esvaziar, enxaguar e amassar", "Destino": "Reciclagem mecânica / polímeros"},
            {"Categoria": "Papel / Papelão", "Cor CONAMA": "Azul", "Preparo Obrigatório": "Manter seco e sem gordura", "Destino": "Fábricas de celulose e papel"},
            {"Categoria": "Vidro", "Cor CONAMA": "Verde", "Preparo Obrigatório": "Lavar; embalar cacos com proteção", "Destino": "Fornos de vidraria (100% reciclável)"},
            {"Categoria": "Metal", "Cor CONAMA": "Amarelo", "Preparo Obrigatório": "Limpar e amassar latas", "Destino": "Siderurgia e fundição"},
            {"Categoria": "Orgânico", "Cor CONAMA": "Marrom", "Preparo Obrigatório": "Separar de plásticos e metais", "Destino": "Compostagem e biodigestão"},
            {"Categoria": "Eletrônico (E-lixo)", "Cor CONAMA": "Laranja / Ecoponto", "Preparo Obrigatório": "Manter seco; isolar baterias", "Destino": "Logística reversa especializada"},
        ]
    )
    st.table(guia)