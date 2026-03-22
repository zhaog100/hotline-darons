FROM python:3.11-slim

WORKDIR /app

# Installation des dépendances
RUN pip install --no-cache-dir python-telegram-bot google-genai

# Copie du code
COPY bot.py /app/bot.py

# Commande de lancement
CMD ["python", "bot.py"]
