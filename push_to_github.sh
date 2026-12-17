#!/bin/bash

# Script pour pousser le projet sur GitHub

set -e

REPO_NAME="import-photo-organizer"
GITHUB_USER="${GITHUB_USERNAME:-}"
GITHUB_TOKEN="${GITHUB_TOKEN:-}"

echo "📦 Archivage du projet sur GitHub..."

# Vérifier si on est dans un repo git
if [ ! -d ".git" ]; then
    echo "❌ Ce n'est pas un dépôt Git. Initialisation requise..."
    read -p "Voulez-vous initialiser ce dossier comme dépôt Git ? (y/n) " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git init
        git add .
        git commit -m "Initial commit: Organisateur de Photos & Vidéos"
        
        # Demander le nom du repo GitHub
        read -p "Nom du dépôt GitHub (ex: import-photo-organizer): " REPO_NAME
        
        # Créer le remote
        git remote add origin "https://${GITHUB_USER}:${GITHUB_TOKEN}@github.com/${GITHUB_USER}/${REPO_NAME}.git"
        git push -u origin main
    else
        echo "Abandonné."
        exit 1
    fi
else
    echo "✅ Déjà initialisé comme dépôt Git"
    
    # Vérifier si le remote GitHub existe
    if ! git remote -v | grep -q "github.com"; then
        echo "❌ Aucun remote GitHub trouvé. Configuration requise..."
        read -p "Votre nom GitHub : " GITHUB_USER
        read -sp "Votre token GitHub (optionnel) : " GITHUB_TOKEN
        echo
        
        if [ -n "$GITHUB_TOKEN" ]; then
            git remote add origin "https://${GITHUB_USER}:${GITHUB_TOKEN}@github.com/${GITHUB_USER}/${REPO_NAME}.git"
        else
            git remote add origin "https://github.com/${GITHUB_USER}/${REPO_NAME}.git"
        fi
    fi
    
    # Vérifier si le repo existe déjà sur GitHub
    if ! git ls-remote "https://github.com/${GITHUB_USER}/${REPO_NAME}.git" > /dev/null 2>&1; then
        echo "❌ Le dépôt ${GITHUB_USER}/${REPO_NAME} n'existe pas sur GitHub."
        read -p "Voulez-vous le créer ? (y/n) " -n 1 -r
        echo
        
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            # Créer le repo via API ou web
            echo "📦 Création du dépôt sur GitHub..."
            curl -X POST "https://api.github.com/user/repos" \
                -H "Authorization: token ${GITHUB_TOKEN}" \
                -d "{\"name\":\"${REPO_NAME}\",\"private\":false,\"description\":\"Organisateur de Photos & Vidéos\",\"auto_init\":true}"
        else
            exit 1
        fi
    fi
    
    # Push le code
    echo "🚀 Push du code vers GitHub..."
    git push -u origin main --force-with-lease
    
    echo ""
    echo "✅ Projet poussé avec succès sur https://github.com/${GITHUB_USER}/${REPO_NAME}"
fi
