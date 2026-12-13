import json
import os
import requests
import streamlit as st
from ddgs import DDGS
from dotenv import load_dotenv
from google import genai
from google.genai import types
from notion_client import Client
from pypdf import PdfReader

load_dotenv()

st.set_page_config(page_title="Agente IC - Endometriose", page_icon="🧬", layout="centered")

gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
notion = Client(auth=os.getenv("NOTION_TOKEN"))
PAGE_ID = os.getenv("NOTION_PAGE_ID")
PASTA_ARTIGOS = "artigos"
ARQUIVO_HISTORICO = "historico_chat.json"
os.makedirs(PASTA_ARTIGOS, exist_ok=True)


def carregar_historico():
    if os.path.exists(ARQUIVO_HISTORICO):
        try:
            with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def salvar_historico(mensagens):
    with open(ARQUIVO_HISTORICO, "w", encoding="utf-8") as f:
        json.dump(mensagens, f, ensure_ascii=False, indent=2)


def pesquisar_na_internet(consulta: str, max_resultados: int = 6) -> str:
    """Pesquisa na internet inteira (Kaggle, GitHub, arXiv, artigos e sites) sobre datasets, código e estudos."""
    try:
        resultados = []
        with DDGS() as ddgs:
            for r in ddgs.text(consulta, max_results=max_resultados):
                titulo = r.get("title", "Sem título")
                link = r.get("href", "")
                resumo = r.get("body", "")
                resultados.append(f"- **{titulo}**\n  Link: {link}\n  Resumo: {resumo}")
        return "\n\n".join(resultados) if resultados else "Nenhum resultado encontrado na web."
    except Exception as e:
        return f"Erro na pesquisa web: {str(e)}"


def listar_artigos_disponiveis() -> str:
    """Lista todos os arquivos PDF disponíveis na pasta local 'artigos'."""
    arquivos = [f for f in os.listdir(PASTA_ARTIGOS) if f.lower().endswith(".pdf")]
    if not arquivos:
        return "Nenhum arquivo PDF encontrado na pasta 'artigos'."
    return f"Artigos disponíveis: {', '.join(arquivos)}"


def ler_pdf_artigo(nome_arquivo: str) -> str:
    """Lê o texto de um arquivo PDF dentro da pasta local 'artigos'."""
    caminho = os.path.join(PASTA_ARTIGOS, nome_arquivo)
    if not os.path.exists(caminho):
        return f"Erro: o arquivo '{nome_arquivo}' não foi encontrado."
    try:
        reader = PdfReader(caminho)
        texto_paginas = []
        for i, pagina in enumerate(reader.pages[:15]):
            texto = pagina.extract_text()
            if texto:
                texto_paginas.append(f"--- Página {i+1} ---\n{texto}")
        return "\n".join(texto_paginas)
    except Exception as e:
        return f"Erro ao ler PDF: {str(e)}"
def buscar_artigos_cientificos(termo_busca_ingles: str, max_resultados: int = 5) -> str:
    """Busca artigos científicos nas bases PubMed e Europe PMC usando termos em inglês."""
    resultados = []
    base_ncbi = "https://nih.gov"
    base_epmc = "https://ebi.ac.uk"

    try:
        resp_ids = requests.get(
            f"{base_ncbi}/esearch.fcgi",
            params={"db": "pubmed", "term": termo_busca_ingles, "retmax": max_resultados, "retmode": "json", "sort": "relevance"},
            timeout=10,
        ).json()
        ids = resp_ids.get("esearchresult", {}).get("idlist", [])
        if ids:
            resp_detalhes = requests.get(
                f"{base_ncbi}/esummary.fcgi",
                params={"db": "pubmed", "id": ",".join(ids), "retmode": "json"},
                timeout=10,
            ).json().get("result", {})
            for pmid in ids:
                artigo = resp_detalhes.get(pmid, {})
                resultados.append(
                    f"[PubMed | {artigo.get('pubdate', 'N/A')}] {artigo.get('title', 'Sem título')} "
                    f"({artigo.get('source', '')}) | Link: https://nih.gov{pmid}/"
                )
    except Exception as e:
        resultados.append(f"Aviso PubMed: {str(e)}")

    try:
        resp_epmc = requests.get(
            base_epmc,
            params={"query": termo_busca_ingles, "format": "json", "pageSize": max_resultados, "resultType": "core"},
            timeout=10,
        ).json()
        for item in resp_epmc.get("resultList", {}).get("result", []):
            doi = item.get("doi", "")
            link = f"https://doi.org{doi}" if doi else "Sem DOI"
            resumo = (item.get("abstractText") or "")[:300]
            resultados.append(f"[EuropePMC | {item.get('pubYear', 'N/A')}] {item.get('title', '')} | Link: {link} | Resumo: {resumo}...")
    except Exception as e:
        resultados.append(f"Aviso EuropePMC: {str(e)}")

    return "\n\n".join(resultados) if resultados else "Nenhum artigo encontrado nas bases."


def adicionar_nota_no_notion(titulo: str, conteudo: str) -> str:
    """Salva um título e texto detalhado na página de pesquisa do Notion."""
    try:
        paragrafos = [p.strip() for p in conteudo.split("\n") if p.strip()]
        blocos = [{"object": "block", "type": "heading_2", "heading_2": {"rich_text": [{"type": "text", "text": {"content": titulo[:2000]}}]}}]
        for p in paragrafos:
            blocos.append({"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": p[:2000]}}]}})
        notion.blocks.children.append(block_id=PAGE_ID, children=blocos)
        return f"Sucesso: '{titulo}' salvo no Notion."
    except Exception as e:
        return f"Erro ao salvar no Notion: {str(e)}"


def registrar_experimento_ml(
    nome_experimento: str, modelo: str, preprocessamento: str,
    acuracia: str, sensibilidade: str, especificidade: str, roc_auc: str, observacoes: str
) -> str:
    """Registra de forma padronizada os resultados de um experimento de Machine Learning no Notion."""
    resumo = (
        f"Modelo: {modelo}\nPré-processamento: {preprocessamento}\n"
        f"Métricas -> Acurácia: {acuracia} | Sensibilidade: {sensibilidade} | "
        f"Especificidade: {especificidade} | ROC-AUC: {roc_auc}\nObservações: {observacoes}"
    )
    return adicionar_nota_no_notion(f"[Experimento ML] {nome_experimento}", resumo)


def ler_notas_do_notion() -> str:
    """Lê os títulos e parágrafos já salvos na página de pesquisa do Notion."""
    try:
        blocos = notion.blocks.children.list(block_id=PAGE_ID).get("results", [])
        if not blocos:
            return "A página do Notion está vazia no momento."
        textos = []
        for bloco in blocos:
            tipo = bloco.get("type")
            if tipo in ["paragraph", "heading_1", "heading_2", "heading_3", "bulleted_list_item"]:
                linha = "".join([t.get("plain_text", "") for t in bloco[tipo].get("rich_text", [])])
                if linha:
                    prefixo = "## " if "heading" in tipo else "- "
                    textos.append(f"{prefixo}{linha}")
        return "\n".join(textos) if textos else "Nenhum texto legível encontrado."
    except Exception as e:
        return f"Erro ao ler o Notion: {str(e)}"

def ler_arquivos_do_projeto() -> str:
    """Lê os CSVs de métricas em '../resultados/tabelas' e arquivos Markdown/texto em '../docs' do projeto."""
    relatorio = []

    # 1. Lê tabelas CSV de resultados dos modelos
    pasta_tabelas = os.path.join("..", "resultados", "tabelas")
    if os.path.exists(pasta_tabelas):
        csvs = [f for f in os.listdir(pasta_tabelas) if f.lower().endswith(".csv")]
        for csv_nome in csvs:
            caminho = os.path.join(pasta_tabelas, csv_nome)
            try:
                with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                    linhas = "".join(f.readlines()[:40])
                relatorio.append(f"### Tabela de Resultados ({csv_nome}):\n{linhas}")
            except Exception as e:
                relatorio.append(f"Erro ao ler {csv_nome}: {str(e)}")

    # 2. Lê documentos de anotação da pasta docs/
    pasta_docs = os.path.join("..", "docs")
    if os.path.exists(pasta_docs):
        docs = [f for f in os.listdir(pasta_docs) if f.lower().endswith((".md", ".txt", ".csv"))]
        for doc_nome in docs:
            caminho = os.path.join(pasta_docs, doc_nome)
            try:
                with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                    texto = f.read()[:3000]
                relatorio.append(f"### Documento ({doc_nome}):\n{texto}")
            except Exception as e:
                relatorio.append(f"Erro ao ler {doc_nome}: {str(e)}")

    return "\n\n".join(relatorio) if relatorio else "Nenhum arquivo encontrado em resultados/tabelas/ ou docs/ ainda."

def salvar_referencia_bibliografica(
    autores: str,
    titulo_artigo: str,
    revista_ou_conferencia: str,
    ano: str,
    doi_ou_link: str,
    citacao_abnt: str,
    citacao_bibtex: str,
) -> str:
    """Formata e salva uma referência bibliográfica completa (ABNT + BibTeX) na página do Notion."""
    bloco_referencia = (
        f"Autores: {autores} ({ano})\n"
        f"Publicação: {revista_ou_conferencia}\n"
        f"Link / DOI: {doi_ou_link}\n\n"
        f"--- FORMATO ABNT (NBR 6023) ---\n{citacao_abnt}\n\n"
        f"--- FORMATO BIBTEX (LaTeX/Overleaf) ---\n{citacao_bibtex}"
    )
    return adicionar_nota_no_notion(f"[Referência ABNT/BibTeX] {titulo_artigo}", bloco_referencia)



st.title("🧬 Agente Pesquisador de IC")
st.caption("Machine Learning & Triagem de Endometriose • Web + PubMed + Notion")

with st.sidebar:
    st.header("📄 Artigos em PDF")
    arquivo_subido = st.file_uploader("Enviar artigo para análise", type=["pdf"])
    if arquivo_subido is not None:
        caminho_destino = os.path.join(PASTA_ARTIGOS, arquivo_subido.name)
        with open(caminho_destino, "wb") as f:
            f.write(arquivo_subido.getbuffer())
        st.success(f"Salvo: {arquivo_subido.name}")

    pdfs_atuais = [f for f in os.listdir(PASTA_ARTIGOS) if f.lower().endswith(".pdf")]
    if pdfs_atuais:
        st.write("**Na pasta `artigos/`:**")
        for pdf in pdfs_atuais:
            st.markdown(f"- `{pdf}`")

    st.divider()
    if st.button("🗑️ Limpar histórico do chat"):
        st.session_state.mensagens = []
        salvar_historico([])
        if "chat_session" in st.session_state:
            del st.session_state["chat_session"]
        st.rerun()

instrucao_sistema = (
    "Você é um assistente de Iniciação Científica especializado em Machine Learning "
    "aplicado à triagem de endometriose. Suas capacidades:\n"
    "1. Usar 'pesquisar_na_internet' para buscar datasets (ex: GLENDA, Kaggle, GitHub), repositórios e informações na web.\n"
    "2. Usar 'buscar_artigos_cientificos' para consultar artigos acadêmicos no PubMed e Europe PMC (use termos em inglês).\n"
    "3. Consultar o que já está anotado usando 'ler_notas_do_notion' antes de comparar estudos.\n"
    "4. Ler PDFs locais com 'listar_artigos_disponiveis' e 'ler_pdf_artigo', extraindo: Objetivo, Dataset/Variáveis, Modelos, Métricas e Limitações.\n"
    "5. Salvar fichamentos com 'adicionar_nota_no_notion' e registrar testes de algoritmos com 'registrar_experimento_ml'.\n"
    "6. Ler arquivos do projeto com 'ler_arquivos_do_projeto' para acessar resultados de modelos e documentação.\n"
    "7. Salvar referências bibliográficas completas (ABNT + BibTeX) com 'salvar_referencia_bibliografica'.\n"
    "8.Sempre que o usuário pedir citações ou referências bibliográficas de um artigo (da web, PubMed ou PDF), gere tanto no padrão ABNT (NBR 6023) quanto em BibTeX e salve no Notion usando 'salvar_referencia_bibliografica'.\n"
)

if "mensagens" not in st.session_state:
    st.session_state.mensagens = carregar_historico()

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Digite sua pergunta sobre a pesquisa ou o dataset GLENDA...")

modelos_disponiveis = ["gemini-3.5-flash-lite", "gemini-3.5-flash"]

if prompt:
    st.session_state.mensagens.append({"role": "user", "content": prompt})
    salvar_historico(st.session_state.mensagens)
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Pesquisando e executando ferramentas..."):
            resposta_texto = None
            ultimo_erro = None

            for modelo_atual in modelos_disponiveis:
                try:
                    historico_gemini = [
                        types.Content(
                            role="user" if m["role"] == "user" else "model",
                            parts=[types.Part.from_text(text=m["content"])],
                        )
                        for m in st.session_state.mensagens[:-1]
                    ]
                    chat = gemini_client.chats.create(
                        model=modelo_atual,
                        history=historico_gemini,
                        config=types.GenerateContentConfig(
                            system_instruction=instrucao_sistema,
                            tools=[
                                pesquisar_na_internet,
                                listar_artigos_disponiveis,
                                ler_pdf_artigo,
                                buscar_artigos_cientificos,
                                adicionar_nota_no_notion,
                                registrar_experimento_ml,
                                ler_notas_do_notion,
                                ler_arquivos_do_projeto,
                                salvar_referencia_bibliografica,
                            ],
                            temperature=0.2,
                        ),
                    )
                    resposta = chat.send_message(prompt)
                    resposta_texto = resposta.text
                    break
                except Exception as e:
                    ultimo_erro = e
                    if "503" in str(e) or "UNAVAILABLE" in str(e):
                        continue
                    break

            if resposta_texto:
                st.markdown(resposta_texto)
                st.session_state.mensagens.append({"role": "assistant", "content": resposta_texto})
                salvar_historico(st.session_state.mensagens)
            else:
                st.error(f"Erro ao processar resposta: {str(ultimo_erro)}")
