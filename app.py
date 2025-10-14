import gradio as gr
import os
# Importez les fonctions clés de votre script governance_bot
from governance_bot import create_retriever, create_rag_chain, load_and_split_docs
# from langchain_openai import ChatOpenAI # DÉSACTIVÉ: Nécessite un crédit OpenAI
from langchain_community.llms import Ollama # NOUVEAU: Modèle local gratuit
from langchain_community.embeddings import SentenceTransformerEmbeddings

# --- INITIALISATION ET CHARGEMENT DU MODÈLE ---

# Initialisation du LLM (Le cerveau de la réponse)
# Utilisation d'Ollama - Modèle local GRATUIT
llm = Ollama(model="llama3.2", temperature=0.1)

# Initialisation des embeddings locaux
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

# Chargement et préparation des documents une seule fois au démarrage
print("--- Démarrage de l'application Web ---")
print("Chargement des documents et création du Vector Store...")
docs = load_and_split_docs()
retriever = create_retriever(docs)
qa_chain = create_rag_chain(retriever)
print("--- Chatbot prêt pour l'interface web ! ---")


# --- FONCTION DE CHAT POUR L'INTERFACE GRADIO ---

def chat_interface(user_query):
    """
    Fonction qui prend la question de l'utilisateur et retourne la réponse formatée.
    """
    if not user_query:
        return "Veuillez poser une question."

    try:
        # Appelle la chaîne RAG pour obtenir la réponse
        result = qa_chain.invoke({"query": user_query})
        
        response_text = result['result']
        
        # Ajout des sources pour la vérifiabilité (Data Governance essentielle)
        sources = "\n\n**Sources utilisées :**\n"
        for doc in result['source_documents']:
            source_path = doc.metadata.get('source')
            sources += f"- {os.path.basename(source_path)}\n"
            
        return response_text + sources

    except Exception as e:
        # Gestion des erreurs
        if "llama" in str(e).lower() or "ollama" in str(e).lower():
            return "❌ **ERREUR OLLAMA** : Assurez-vous qu'Ollama est installé et que le modèle 'llama3.2' est téléchargé. Installation: https://ollama.ai/download puis 'ollama pull llama3.2'"
        return f"Une erreur inattendue est survenue : {e}"

# --- CRÉATION DE L'INTERFACE WEB AVEC GRADIO ---

title = "🛡️ Chatbot de Gouvernance et Qualité des Données"
description = "Interrogez le Data Catalog, les règles de qualité (DQC) et les politiques de conformité (RGPD). Une source unique de vérité."

# Création de l'interface : un bloc texte pour l'entrée et un pour la sortie
gr.Interface(
    fn=chat_interface,
    inputs=gr.Textbox(lines=3, placeholder="Ex: Quelle est la règle DQC-101 pour CustomerID ?"),
    outputs="markdown", # Utilisation du format Markdown pour une meilleure lisibilité
    title=title,
    description=description,
    theme="soft"
).launch()