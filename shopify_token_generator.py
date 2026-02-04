#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Application Web Flask pour obtenir des tokens Shopify pour vos clients
Déployable sur Heroku, Railway, Render, etc.
"""

from flask import Flask, request, redirect, render_template_string
import requests
import json
from datetime import datetime

app = Flask(__name__)

# CONFIGURATION - Vos identifiants de l'app Shopify
CLIENT_ID = "VOTRE_CLIENT_ID"
CLIENT_SECRET = "VOTRE_CLIENT_SECRET"
SCOPES = "read_products,write_products,read_customers,write_customers,read_orders,write_orders,read_inventory,write_inventory"

# Stockage temporaire des tokens (en production, utilisez une base de données)
tokens_storage = {}

# Template HTML pour la page d'accueil
HOME_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Shopify Token Generator</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #5c6ac4;
            text-align: center;
        }
        input, button {
            width: 100%;
            padding: 12px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-sizing: border-box;
            font-size: 16px;
        }
        button {
            background: #5c6ac4;
            color: white;
            border: none;
            cursor: pointer;
            font-weight: bold;
        }
        button:hover {
            background: #4c59b3;
        }
        .info {
            background: #e8f4fd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #5c6ac4;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔐 Générateur de Token Shopify</h1>
        
        <div class="info">
            <strong>Instructions :</strong>
            <ol>
                <li>Entrez l'URL de la boutique Shopify</li>
                <li>Cliquez sur "Générer le token"</li>
                <li>Autorisez l'application sur Shopify</li>
                <li>Copiez le token généré</li>
            </ol>
        </div>
        
        <form action="/install" method="GET">
            <label for="shop">URL de la boutique :</label>
            <input 
                type="text" 
                id="shop" 
                name="shop" 
                placeholder="exemple: toyoracing.myshopify.com"
                required
            >
            
            <button type="submit">🚀 Générer le token</button>
        </form>
        
        <div style="margin-top: 30px; text-align: center; color: #666;">
            <p><small>Pour Connecteur Shopify → EBP</small></p>
        </div>
    </div>
</body>
</html>
"""

# Template pour afficher le token
TOKEN_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Token Généré</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #5c6ac4;
            text-align: center;
        }
        .success {
            background: #d4edda;
            color: #155724;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #28a745;
        }
        .token-box {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            font-family: monospace;
            word-break: break-all;
            margin: 10px 0;
            border: 1px solid #ddd;
        }
        button {
            background: #5c6ac4;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-weight: bold;
            width: 100%;
            margin: 10px 0;
            font-size: 16px;
        }
        button:hover {
            background: #4c59b3;
        }
        .info {
            background: #fff3cd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #ffc107;
        }
    </style>
    <script>
        function copyToken() {
            const tokenText = document.getElementById('token').innerText;
            navigator.clipboard.writeText(tokenText).then(() => {
                const button = document.getElementById('copyBtn');
                button.innerText = '✅ Copié !';
                setTimeout(() => {
                    button.innerText = '📋 Copier le token';
                }, 2000);
            });
        }
    </script>
</head>
<body>
    <div class="container">
        <h1>✅ Token généré avec succès !</h1>
        
        <div class="success">
            <strong>Boutique :</strong> {{ shop }}<br>
            <strong>Date :</strong> {{ date }}
        </div>
        
        <h3>🔑 Access Token :</h3>
        <div class="token-box" id="token">{{ token }}</div>
        
        <button id="copyBtn" onclick="copyToken()">📋 Copier le token</button>
        
        <div class="info">
            <strong>⚠️ Instructions :</strong>
            <ol>
                <li>Copiez ce token</li>
                <li>Ouvrez votre application "Connecteur Shopify → EBP"</li>
                <li>Allez dans l'onglet "Configuration"</li>
                <li>Collez le token dans le champ "Access Token"</li>
                <li>Sauvegardez</li>
            </ol>
            <p><strong>⚠️ Ne partagez jamais ce token publiquement !</strong></p>
        </div>
        
        <a href="/" style="text-decoration: none;">
            <button style="background: #6c757d;">🔙 Générer un autre token</button>
        </a>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    """Page d'accueil"""
    return render_template_string(HOME_TEMPLATE)

@app.route('/install')
def install():
    """Redirige vers Shopify pour autorisation"""
    shop = request.args.get('shop', '').strip()
    
    # Nettoyer l'URL de la boutique
    shop = shop.replace('https://', '').replace('http://', '')
    if not shop.endswith('.myshopify.com'):
        shop = shop + '.myshopify.com'
    
    # Construire l'URL d'autorisation
    redirect_uri = request.url_root + 'callback'
    auth_url = f"https://{shop}/admin/oauth/authorize"
    auth_url += f"?client_id={CLIENT_ID}"
    auth_url += f"&scope={SCOPES}"
    auth_url += f"&redirect_uri={redirect_uri}"
    auth_url += f"&state={shop}"  # Passer le shop dans state
    
    return redirect(auth_url)

@app.route('/callback')
def callback():
    """Traite le callback de Shopify et récupère le token"""
    shop = request.args.get('shop') or request.args.get('state')
    code = request.args.get('code')
    
    if not code or not shop:
        return "Erreur: Paramètres manquants", 400
    
    # Échanger le code contre un access token
    token_url = f"https://{shop}/admin/oauth/access_token"
    
    payload = {
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'code': code
    }
    
    try:
        response = requests.post(token_url, json=payload)
        response.raise_for_status()
        data = response.json()
        
        access_token = data.get('access_token')
        
        if access_token:
            # Stocker le token (en production, utilisez une vraie base de données)
            tokens_storage[shop] = {
                'token': access_token,
                'scopes': data.get('scope'),
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # Afficher le token
            return render_template_string(
                TOKEN_TEMPLATE,
                shop=shop,
                token=access_token,
                date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )
        else:
            return "Erreur: Impossible de récupérer le token", 500
            
    except Exception as e:
        return f"Erreur: {str(e)}", 500

@app.route('/tokens')
def list_tokens():
    """Liste tous les tokens générés (protégez cette route en production !)"""
    html = "<h1>Tokens générés</h1>"
    html += "<ul>"
    for shop, data in tokens_storage.items():
        html += f"<li><strong>{shop}</strong>: {data['token'][:20]}... (généré le {data['date']})</li>"
    html += "</ul>"
    return html

if __name__ == '__main__':
    # En développement local
    app.run(host='0.0.0.0', port=8000, debug=True)
