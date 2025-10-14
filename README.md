# 🛡️ Chatbot de Gouvernance et Qualité des Données

Un chatbot intelligent basé sur RAG (Retrieval-Augmented Generation) pour interroger automatiquement les politiques de gouvernance des données, les règles de qualité (DQC) et les dictionnaires de données.

## 📋 Table des matières

- [Aperçu](#aperçu)
- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [Options de déploiement](#options-de-déploiement)
- [Structure du projet](#structure-du-projet)
- [Technologies utilisées](#technologies-utilisées)
- [Exemples de questions](#exemples-de-questions)

---

## 🎯 Aperçu

Ce projet permet de créer un assistant conversationnel qui répond aux questions sur :
- **Data Catalog** : Dictionnaire de données, définitions des champs
- **Règles de Qualité (DQC)** : Contraintes et validations des données
- **Politiques de Conformité** : RGPD, conservation des données, règles d'accès

Le chatbot utilise la technique **RAG (Retrieval-Augmented Generation)** pour fournir des réponses précises basées sur vos documents internes, avec traçabilité des sources.

---

## ✨ Fonctionnalités

- ✅ **Réponses contextuelles** basées sur vos documents de gouvernance
- ✅ **Traçabilité des sources** : chaque réponse indique les documents utilisés
- ✅ **3 modes d'utilisation** : Console, Interface Web, ou Hugging Face
- ✅ **100% gratuit** : Aucune clé API OpenAI requise
- ✅ **Local et sécurisé** : Vos données restent sur votre machine
- ✅ **Modèles IA locaux** : Ollama (llama3.2) ou Hugging Face (flan-t5)

---

## 🏗️ Architecture

```
┌─────────────────┐
│  Utilisateur    │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│   Interface (Console ou Web)        │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│   Chaîne RAG (LangChain)            │
│   ┌──────────────┐  ┌─────────────┐│
│   │  Retriever   │  │     LLM     ││
│   │  (ChromaDB)  │  │  (Ollama/   ││
│   │              │  │   HF)       ││
│   └──────────────┘  └─────────────┘│
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│  Documents de Gouvernance (.txt)    │
│  - data_dictionary.txt              │
│  - compliance_policy.txt            │
└─────────────────────────────────────┘
```

---

## 📦 Installation

### Prérequis

- **Python 3.8+**
- **Git**

### Étape 1 : Cloner le projet

```bash
git clone https://github.com/soniabeko/chatbot-sql-postgres.git
cd chatbot-sql-postgres
```

### Étape 2 : Créer un environnement virtuel

```bash
python -m venv venv
```

**Windows :**
```powershell
.\venv\Scripts\Activate.ps1
```

**Linux/Mac :**
```bash
source venv/bin/activate
```

### Étape 3 : Installer les dépendances

```bash
pip install langchain langchain-community chromadb sentence-transformers gradio
```

**Pour utiliser Ollama (recommandé) :**
1. Téléchargez Ollama : [https://ollama.ai/download](https://ollama.ai/download)
2. Installez le modèle llama3.2 :
   ```bash
   ollama pull llama3.2
   ```

**Pour utiliser Hugging Face (alternative) :**
```bash
pip install transformers torch
```

---

## 🚀 Utilisation

### Option 1 : Mode Console avec Ollama (Recommandé)

```bash
python governance_bot.py
```

**Avantages :**
- Réponses de haute qualité
- Rapide après le premier chargement
- Modèle puissant (llama3.2)

**Exemple d'interaction :**
```
[VOUS] : Quelle est la règle DQC-101 ?
[BOT] : La règle DQC-101 concerne le CustomerID...
--- Sources utilisées :
- data_dictionary.txt
```

---

### Option 2 : Interface Web avec Gradio

```bash
python app.py
```

Ouvrez votre navigateur à l'adresse : **http://127.0.0.1:7860**

**Avantages :**
- Interface graphique intuitive
- Idéal pour les démonstrations
- Accessible depuis n'importe quel navigateur

---

### Option 3 : Mode Console avec Hugging Face

```bash
python governance_bot_huggingface.py
```

**Avantages :**
- Aucune installation externe requise
- Léger (~80 MB)
- Fonctionne hors ligne

---

## 📂 Structure du projet

```
chatbot-sql-postgres/
│
├── governance_bot.py                    # Version console avec Ollama
├── governance_bot_huggingface.py        # Version console avec Hugging Face
├── app.py                               # Interface web Gradio
│
├── data_governance_docs/                # 📁 Documents de gouvernance
│   ├── data_dictionary.txt              # Dictionnaire de données
│   └── compliance_policy.txt            # Politiques de conformité
│
├── chroma_data/                         # 📁 Base vectorielle (générée automatiquement)
│
├── vanna_stable_env/                    # 📁 Environnement virtuel Python
│
├── .gitignore                           # Fichiers ignorés par Git
└── README.md                            # Cette documentation
```

---

## 🛠️ Technologies utilisées

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| **Framework RAG** | LangChain | Orchestration de la chaîne de traitement |
| **Base vectorielle** | ChromaDB | Stockage et recherche sémantique |
| **Embeddings** | SentenceTransformers (all-MiniLM-L6-v2) | Conversion texte → vecteurs |
| **LLM (Option 1)** | Ollama (llama3.2) | Génération de réponses (local) |
| **LLM (Option 2)** | Hugging Face (flan-t5-small) | Génération de réponses (local) |
| **Interface Web** | Gradio | Interface utilisateur graphique |
| **Langage** | Python 3.8+ | Développement |

---

## 💬 Exemples de questions

Voici des exemples de questions que vous pouvez poser au chatbot :

### Questions sur le Data Catalog
- "Qu'est-ce que CustomerID ?"
- "Quelle est la définition de TransactionAmount ?"
- "D'où provient le champ AccountCreationDate ?"

### Questions sur les règles de qualité
- "Quelle est la règle DQC-101 ?"
- "Quelles sont les contraintes sur CustomerID ?"
- "Quelles règles s'appliquent aux dates ?"

### Questions sur la conformité
- "Quelles sont les règles RGPD pour CustomerID ?"
- "Combien de temps doit-on conserver les données financières ?"
- "Qui peut accéder aux tables source ?"

---

## 🔧 Configuration avancée

### Ajouter vos propres documents

1. Placez vos fichiers `.txt` dans le dossier `data_governance_docs/`
2. Relancez le chatbot (il rechargera automatiquement les documents)

### Modifier le modèle LLM

**Dans `governance_bot.py` ou `app.py` (ligne 23) :**
```python
llm = Ollama(model="llama3.2", temperature=0.1)  # Changez "llama3.2" par un autre modèle
```

**Modèles Ollama disponibles :**
- `llama3.2` (recommandé)
- `mistral`
- `phi3`

### Ajuster le nombre de sources récupérées

**Dans `governance_bot.py` (ligne 70) :**
```python
return vectorstore.as_retriever(search_kwargs={"k": 3})  # Changez 3 par 5 pour plus de contexte
```

---

## 🐛 Dépannage

### Erreur : "Failed to resolve 'huggingface.co'"
**Solution :** C'est juste un avertissement. Les modèles sont déjà en cache local. Le chatbot fonctionne normalement.

### Erreur : "Ollama not found"
**Solution :** 
1. Installez Ollama : [https://ollama.ai/download](https://ollama.ai/download)
2. Téléchargez le modèle : `ollama pull llama3.2`
3. Vérifiez qu'Ollama est en cours d'exécution

### Le chatbot répond "Je ne trouve pas l'information"
**Solution :** 
- Vérifiez que vos documents `.txt` sont bien dans `data_governance_docs/`
- Supprimez le dossier `chroma_data/` et relancez (pour recréer la base vectorielle)

### Interface web ne s'ouvre pas
**Solution :** 
- Vérifiez que le port 7860 n'est pas déjà utilisé
- Ouvrez manuellement : http://127.0.0.1:7860

---

## 📊 Performances

| Métrique | Valeur |
|----------|--------|
| Temps de chargement initial | ~10-30 secondes |
| Temps de réponse (après chargement) | 2-5 secondes |
| Taille du modèle Ollama | ~2 GB |
| Taille du modèle Hugging Face | ~80 MB |
| Mémoire RAM requise | 4-8 GB |

---

## 🤝 Contribution

Les contributions sont les bienvenues ! Pour contribuer :

1. Forkez le projet
2. Créez une branche (`git checkout -b feature/amelioration`)
3. Committez vos changements (`git commit -m 'Ajout d'une fonctionnalité'`)
4. Pushez vers la branche (`git push origin feature/amelioration`)
5. Ouvrez une Pull Request

---

## 📝 Licence

Ce projet est sous licence MIT. Vous êtes libre de l'utiliser, le modifier et le distribuer.

---

## 👤 Auteur

**Sonia Beko**
- GitHub : [@soniabeko](https://github.com/soniabeko)
- Projet : [chatbot-sql-postgres](https://github.com/soniabeko/chatbot-sql-postgres)

---

## 🙏 Remerciements

- [LangChain](https://www.langchain.com/) pour le framework RAG
- [Ollama](https://ollama.ai/) pour les modèles LLM locaux
- [Hugging Face](https://huggingface.co/) pour les modèles open-source
- [Gradio](https://gradio.app/) pour l'interface web

---

## 📞 Support

Pour toute question ou problème :
- Ouvrez une [issue sur GitHub](https://github.com/soniabeko/chatbot-sql-postgres/issues)
- Consultez la section [Dépannage](#-dépannage)

---

**Dernière mise à jour :** Octobre 2025
