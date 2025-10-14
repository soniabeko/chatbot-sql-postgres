# Governance bot
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import Chroma
# Importations modifiées pour les embeddings locaux :
# from langchain_openai import ChatOpenAI # DÉSACTIVÉ: Nécessite un crédit OpenAI
from langchain_community.llms import Ollama # NOUVEAU: Modèle local gratuit
from langchain_community.embeddings import SentenceTransformerEmbeddings # NOUVEAU: Modèle local
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# =======================================================
# CONFIGURATION
# =======================================================
DOC_DIR = "data_governance_docs"

# -------------------------------------------------------
# 1. INITIALISATION DES COMPOSANTS IA
# -------------------------------------------------------

# Le cerveau qui génère la réponse (Modèle LOCAL via Ollama - GRATUIT)
llm = Ollama(model="llama3.2", temperature=0.1)

# Le modèle qui convertit le texte en nombres pour la recherche (Modèle local)
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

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
    # Plus besoin de clé OpenAI avec Ollama !
    print("ℹ️  Utilisation d'Ollama (modèle local gratuit). Assurez-vous qu'Ollama est installé et que le modèle 'llama3.2' est téléchargé.")
    print("   Installation: https://ollama.ai/download puis 'ollama pull llama3.2'")

    # 1. Préparation des données
    docs = load_and_split_docs()
    if not docs: return

    # 2. Création de la base vectorielle (utilise le modèle local, pas de quota OpenAI ici)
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
            # Cette erreur sera uniquement liée au quota pour l'appel final de ChatOpenAI
            print(f"Une erreur est survenue lors de la requête de l'IA (probablement un quota OpenAI épuisé, car l'embedding est local). Détail: {e}")

if __name__ == "__main__":
    main()