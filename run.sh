#!/bin/bash
echo "📦 Création de l'environnement virtuel (VENV)..."
python3 -m venv venv

echo "📦 Installation des dépendances dans le VENV..."
./venv/bin/pip install -q python-telegram-bot google-genai

echo "🔑 Chargement des clés depuis .env..."
export $(grep -v '^#' .env | xargs)

echo "🚀 Lancement du bot en arrière-plan..."
nohup ./venv/bin/python bot.py > bot.log 2>&1 &

echo "✅ Bot démarré ! Tu peux voir les logs avec la commande :"
echo "tail -f bot.log"
