# Knowledge Base — Base de connaissances

Ce dossier contient la base de connaissances chargée par le bot au démarrage.
Tous les fichiers `.md` sont automatiquement indexés par le système RAG.

## Structure recommandée

Chaque fichier doit être structuré avec des titres `##` (H2) — ils définissent les chunks de recherche.

```markdown
# Titre du document

## Section 1
Contenu de la section...

## Section 2
Contenu de la section...
```

## Comment personnaliser

1. Créer un nouveau fichier `.md` dans ce dossier
2. Ajouter les informations spécifiques à votre famille
3. Redémarrer le bot (il recharge la base au démarrage)

## Bonnes pratiques

- **Sois précis** : "Box Freebox Delta" vaut mieux que "la box"
- **Décris les problèmes du point de vue de l'utilisateur**
- **Garde les sections courtes** : une section = un sujet
- **Ne mets jamais de vrais mots de passe** dans ces fichiers

## Exemple

```markdown
## Télévision

- Modèle : Samsung UE55TU7125
- Box IPTV : Freebox Player
- Télécommande : télécommande noire avec bouton rouge

### Problèmes fréquents (Télévision)
- "La télé ne s'allume pas" → Vérifier que la prise est branchée
- "Je n'ai plus de son" → Appuyer sur volume +
```

## Sécurité

⚠️ **Ne jamais noter dans ces fichiers :**
- Mots de passe réels
- Codes PIN bancaires
- Numéros de carte bancaire
- IBAN

Ces informations ne doivent jamais transiter par le bot.
