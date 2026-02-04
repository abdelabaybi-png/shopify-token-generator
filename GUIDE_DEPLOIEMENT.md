# 🌐 Guide de Déploiement - Générateur de Token Shopify

Ce guide vous explique comment héberger votre générateur de tokens Shopify en ligne.

## 📦 Fichiers nécessaires

- `shopify_token_generator.py` - L'application web
- `requirements.txt` - Les dépendances Python
- `Procfile` - Configuration pour Heroku

## 🚀 Option 1 : Déployer sur Render.com (RECOMMANDÉ - Gratuit)

### Étape 1 : Créer un compte
1. Allez sur https://render.com
2. Créez un compte gratuit (avec GitHub ou email)

### Étape 2 : Créer un nouveau Web Service
1. Cliquez sur "New +" > "Web Service"
2. Connectez votre compte GitHub (ou utilisez "Public Git repository")
3. Si vous n'avez pas de repo GitHub :
   - Choisissez "Public Git repository"
   - URL : Créez d'abord un repo GitHub avec ces fichiers

### Étape 3 : Configuration
```
Name: shopify-token-generator
Environment: Python 3
Build Command: pip install -r requirements.txt
Start Command: gunicorn shopify_token_generator:app --bind 0.0.0.0:$PORT
```

### Étape 4 : Variables d'environnement
Ajoutez ces variables dans "Environment" :
```
CLIENT_ID = VOTRE_CLIENT_ID
CLIENT_SECRET = VOTRE_CLIENT_SECRET
```

### Étape 5 : Déployer
1. Cliquez sur "Create Web Service"
2. Attendez quelques minutes
3. Vous obtiendrez une URL : `https://votre-app.onrender.com`

---

## 🌍 Option 2 : Déployer sur Railway.app (Gratuit)

### Étape 1 : Créer un compte
1. Allez sur https://railway.app
2. Créez un compte avec GitHub

### Étape 2 : Nouveau projet
1. Cliquez sur "New Project"
2. Choisissez "Deploy from GitHub repo"
3. Sélectionnez votre repo (ou créez-en un)

### Étape 3 : Configuration
Railway détecte automatiquement Python et Flask.
Ajoutez ces variables d'environnement :
```
CLIENT_ID = VOTRE_CLIENT_ID
CLIENT_SECRET = VOTRE_CLIENT_SECRET
PORT = 8000
```

### Étape 4 : Déployer
1. Railway déploie automatiquement
2. Cliquez sur "Settings" > "Generate Domain"
3. Vous obtiendrez une URL : `https://votre-app.up.railway.app`

---

## ☁️ Option 3 : Déployer sur Heroku (Payant après 2022)

### Étape 1 : Créer un compte
1. Allez sur https://heroku.com
2. Créez un compte

### Étape 2 : Créer une nouvelle app
1. Dashboard > "Create new app"
2. Nom : `shopify-token-generator`
3. Région : Europe

### Étape 3 : Déployer
Méthode GitHub (recommandée) :
1. "Deploy" tab > "GitHub"
2. Connectez votre repo GitHub
3. "Enable Automatic Deploys"

OU Méthode Heroku CLI :
```bash
heroku login
heroku create shopify-token-generator
git push heroku main
```

### Étape 4 : Variables d'environnement
```bash
heroku config:set CLIENT_ID=VOTRE_CLIENT_ID
heroku config:set CLIENT_SECRET=VOTRE_CLIENT_SECRET
```

---

## ⚙️ Configuration de l'app Shopify

Une fois votre app déployée, mettez à jour votre app Shopify :

1. Dev Dashboard > Votre app > Settings
2. Modifiez les URLs :
   ```
   app_url: https://votre-app.onrender.com
   preferences_url: https://votre-app.onrender.com/callback
   ```
3. Sauvegardez

---

## 📝 Utilisation

### Pour générer un token pour un client :

1. Envoyez ce lien à votre client :
   ```
   https://votre-app.onrender.com/?shop=boutique-client.myshopify.com
   ```

2. Le client clique, autorise l'app

3. Le token s'affiche automatiquement

4. Le client copie le token et vous l'envoie

---

## 🔒 Sécurité (Pour production)

Si vous voulez sécuriser l'accès :

1. Ajoutez un mot de passe :
   ```python
   @app.route('/')
   def home():
       password = request.args.get('password')
       if password != 'MON_MOT_DE_PASSE_SECRET':
           return "Accès refusé", 403
       return render_template_string(HOME_TEMPLATE)
   ```

2. Utilisez HTTPS (automatique sur Render/Railway/Heroku)

3. Stockez les tokens dans une vraie base de données (PostgreSQL)

---

## 🆘 Dépannage

### L'app ne démarre pas
- Vérifiez que `requirements.txt` et `Procfile` sont présents
- Vérifiez les logs : `heroku logs --tail` (Heroku) ou dans le dashboard (Render/Railway)

### Erreur 401 sur Shopify
- Vérifiez que les URLs de redirection correspondent exactement
- Vérifiez le CLIENT_ID et CLIENT_SECRET

### Token non généré
- Vérifiez les variables d'environnement
- Regardez les logs pour les erreurs

---

## 📞 Support

Pour toute question, consultez :
- Render : https://docs.render.com/
- Railway : https://docs.railway.app/
- Heroku : https://devcenter.heroku.com/
