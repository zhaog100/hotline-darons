# 🛡️ Hotline Darons (Family IT Helpdesk L1)

Un assistant IA multimodal (Telegram Bot) conçu spécifiquement pour faire le support informatique de niveau 1 pour vos parents/proches.

## ✨ Pourquoi ce projet ? (L'approche "Architecte Pragmatique")

Le marché regorge de bots de support client, mais le support *familial* a des contraintes uniques :
1. **La Friction UX :** Ils ne veulent pas taper du texte. Ils veulent envoyer une note vocale WhatsApp/Telegram en panique, avec une photo floue de leur écran de TV ou d'ordinateur.
2. **La Sécurité (Critique) :** Ils vont photographier leur écran de banque ou leur carnet de mots de passe. Hors de question que ces images soient stockées sur un serveur ou transitent par des pipelines complexes.
3. **Le Coût (Tokenomics) :** Utiliser Whisper (Voix -> Texte) + Vision (Image -> Texte) + LLM (Raisonnement) coûte cher en appels API et en latence.

## 🏗️ Architecture "Zero-Retention & Cost-Killer"

Ce projet résout ces problèmes grâce à une architecture minimaliste et ultra-optimisée :

- **Multimodalité Native (Gemini 2.5 Flash) :** Le bot prend le fichier audio natif (`.ogg` de Telegram) ET l'image `.jpg` de l'écran et les envoie *ensemble* dans un seul et même prompt au modèle Gemini 2.5 Flash. Résultat : latence quasi nulle et coût dérisoire.
- **Zero-Retention State :** Parce que sur Telegram, l'utilisateur envoie souvent la photo *puis* le vocal dans deux messages séparés, le bot doit garder un "contexte". Plutôt qu'une base de données, la photo est stockée en RAM uniquement (`bytearray`) et automatiquement détruite au bout de 5 minutes.
- **Guardrails PII In-Prompt :** Le modèle est paramétré pour bloquer l'analyse s'il détecte un IBAN, un numéro de carte ou un mot de passe.

## 🚀 Déploiement (Production-Ready)

### Prérequis
- Un Token Telegram Bot (via [@BotFather](https://t.me/botfather))
- Une clé API Google Gemini Studio (gratuite)

### Lancement via Docker (Recommandé)

```bash
docker-compose up -d
```

## 💰 Bounties & Contribution (Traction)

Ce projet est pensé par et pour la communauté des développeurs qui font le support informatique de leur famille. Pour accélérer son développement, **nous utilisons un système de Bounties (récompenses financières pour les PR acceptées)** via [Polar.sh / Algora / Github Sponsors] (lien à définir).

### 🎯 Bounties Actuels :
- 🥇 **Portage WhatsApp via Twilio API** (Bounty Actif : $XX)
- 🥈 **Intégration d'un module RAG (Base de connaissances sur-mesure)** (Bounty Actif : $XX)
- 🥉 **Dashboard "Admin" en Streamlit pour voir les escalades Niveau 2** (Bounty Actif : $XX)

### 🤝 Comment contribuer ?
1. Checkez les issues avec le label `bounty` ou `good first issue`.
2. Assignez-vous l'issue.
3. Proposez votre Pull Request.
4. Si la PR est mergée, la prime est automatiquement versée !

**⭐ Vous aimez le projet ? Laissez une Star sur le repo pour nous aider à gagner en visibilité !**

## 🛠️ Stack Technique
- Python 3.11
- `python-telegram-bot` (v20+)
- `google-genai` (Official Google AI SDK)
## ⚖️ Licence & Commercialisation
Ce projet est sous **PolyForm Noncommercial License 1.0.0**.
- ✅ **Ce que vous pouvez faire :** L'installer pour vos propres parents, le modifier, l'améliorer, proposer des PR (et gagner des Bounties).
- ❌ **Ce que vous ne pouvez pas faire :** Le vendre à des clients, l'héberger en mode SaaS payant, ou l'intégrer dans un produit commercial.

Pour toute utilisation commerciale (ex: intégrer ce bot dans l'offre d'assistance d'un FAI ou d'une mutuelle), **une licence commerciale est requise**. Contactez l'auteur pour en discuter.

