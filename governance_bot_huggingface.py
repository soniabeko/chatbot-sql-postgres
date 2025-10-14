# Governance bot - Version Hugging Face (100% gratuit, sans API)
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import Chroma
from langchain_community.llms import HuggingFacePipeline
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

# =======================================================
# CONFIGURATION
# =======================================================
DOC_DIR = "data_governance_docs"

# -------------------------------------------------------
# 1. INITIALISATION DES COMPOSANTS IA
# -------------------------------------------------------

print("⏳ Chargement du modèle Hugging Face (peut prendre 1-2 minutes)...")

# Modèle de génération de texte (gratuit, local)
# Alternatives: "google/flan-t5-base", "facebook/opt-350m"
model_name = "google/flan-t5-small"  # Léger (~80 MB)
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

pipe = pipeline(
    "text2text-generation",
    model=model,
    tokenizer=tokenizer,
    max_length=512,
    temperature=0.1
)

llm = HuggingFacePipeline(pipeline=pipe)

# Le modèle qui convertit le texte en nombres pour la recherche (Modèle local)
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

print("✅ Modèle chargé avec succès!")

# -------------------------------------------------------
# 2. CHARGEMENT ET FRAGMENTATION (CHUNKING)
# -------------------------------------------------------

def load_and_split_docs():
    """Charge tous les fichiers .txt du dossier et les divise en morceaux (chunks)."""
    documents = []
    
    if not os.path.isdir(DOC_DIR):
        print(f"Erreur : Le dossier {DOC_DIR} est introuvable.")
        return []

    # Charge les fichiers
    for filename in os.listdir(DOC_DIR):
        if filename.endswith(".txt"):
            file_path = os.path.join(DOC_DIR, filename)
            loader = TextLoader(file_path, encoding='utf-8')
            documents.extend(loader.load())
        
    if not documents:
        print("Avertissement : Aucun document trouvé. Le chatbot ne pourra pas répondre.")
        return []
        
    # Diviseur de texte : coupe les documents en morceaux de 1000 caractères
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return text_splitter.split_documents(documents)

# -------------------------------------------------------
# 3. CRÉATION DU VECTEUR STORE (Stockage et Recherche)
# -------------------------------------------------------

def create_retriever(docs):
    """Crée la base vectorielle ChromaDB."""
    print("-> Création/Chargement du Vector Store...")
    # Crée un dossier "./chroma_data" pour stocker la base de données
    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory="./chroma_data" 
    )
    print("-> Vector Store prêt.")
    # Le retriever recherche les 3 morceaux de texte les plus pertinents (k=3)
    return vectorstore.as_retriever(search_kwargs={"k": 3})

# -------------------------------------------------------
# 4. CRÉATION DE LA CHAÎNE RAG
# -------------------------------------------------------

def create_rag_chain(retriever):
    """Définit le rôle de l'IA (le 'prompt' d'instruction) et la chaîne de traitement."""
    
    # Instruction de Data Governance (Le rôle du BOT)
    template = """
    Tu es un expert en Data Governance et Qualité des Données. Ton rôle est de répondre aux questions de l'utilisateur en te basant STRICTEMENT sur le contexte fourni par le Data Catalog et les règles de conformité.
    Si tu ne trouves PAS la réponse dans le contexte fourni, tu dois répondre poliment que l'information est manquante.

    Contexte : {context}
    Question de l'utilisateur : {question}
    Réponse détaillée et précise:
    """
    
    QA_CHAIN_PROMPT = PromptTemplate.from_template(template)

    # La chaîne relie le LLM, le Retriever et le Prompt
    return RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff", 
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
    )

# =======================================================
# FONCTION PRINCIPALE
# =======================================================

def main():
    print("ℹ️  Utilisation de Hugging Face (modèle local gratuit, aucune installation requise)")

    # 1. Préparation des données
    docs = load_and_split_docs()
    if not docs: return

    # 2. Création de la base vectorielle
    retriever = create_retriever(docs)

    # 3. Création de la chaîne RAG
    qa_chain = create_rag_chain(retriever)

    print("\n--- Chatbot Data Governance est prêt ! ---")
    print("Exemples : 'Quelle est la règle de qualité DQC-101 ?' ou 'Qu'est-ce que CustomerID ?'")
    print("Tapez 'exit' pour quitter.")
    
    # 4. Boucle de chat
    while True:
        query = input("\n[VOUS] : ")
        if query.lower() == 'exit':
            break

        print("\n[BOT] : Réponse en cours...")
        try:
            result = qa_chain.invoke({"query": query})
            
            # Affichage de la réponse
            print(result['result'])
            
            # Affichage des sources
            print("\n--- Sources utilisées (Vérifiabilité) :")
            for doc in result['source_documents']:
                source_path = doc.metadata.get('source')
                print(f"- {os.path.basename(source_path)}")

        except Exception as e:
            print(f"Une erreur est survenue : {e}")

if __name__ == "__main__":
    main()
