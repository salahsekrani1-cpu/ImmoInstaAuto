from flask import Flask, render_template, request, redirect, url_for, session
from scraper import ImmoScraper
from instagrapi import Client
import os

app = Flask(__name__)
# Clé obligatoire pour utiliser les "sessions" (sauvegarder les identifiants temporairement)
app.secret_key = "cle_super_secrete_pour_les_sessions"

os.makedirs('static', exist_ok=True)

# L'outil Instagram
cl = Client()

@app.route('/')
def index():
    # Si on n'est pas connecté, on va sur la page de login
    if 'insta_username' not in session:
        return redirect(url_for('login_page'))
    return render_template('dashboard.html')

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            # VRAIE CONNEXION INSTAGRAM
            cl.login(username, password)
            session['insta_username'] = username
            session['insta_password'] = password
            return redirect(url_for('index'))
        except Exception as e:
            return render_template('login.html', error="Identifiants incorrects ou bloqués par Instagram.")
            
    return render_template('login.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    url = request.form.get('url')
    
    # Récupération des vraies données
    data = ImmoScraper.extract_data(url)
    ImmoScraper.format_image_for_instagram(data['image_url'])
    
    # Texte dynamique basé sur le contenu réel du site web
    caption = (
        f"🚨 {data['title']}\n\n"
        f"💰 {data['price']}\n\n"
        f"📝 {data['description']}\n\n"
        f"📩 DM pour plus d'infos ou pour visiter !\n\n"
        f"#immobilier #agenceimmobiliere #nouveaute"
    )
    
    return render_template('dashboard.html', preview=data, caption=caption)

@app.route('/publish', methods=['POST'])
def publish():
    if 'insta_username' not in session:
        return redirect(url_for('login_page'))
        
    caption = request.form.get('caption')
    image_path = "static/insta_post.jpg"
    
    try:
        # On doit se reconnecter à l'instance (sécurité)
        cl.login(session['insta_username'], session['insta_password'])
        
        # VRAIE PUBLICATION SUR INSTAGRAM
        cl.photo_upload(image_path, caption)
        return "✅ PUBLICATION RÉUSSIE ! Va vérifier ton compte Instagram."
        
    except Exception as e:
        return f"❌ Erreur lors de la publication : {str(e)}"

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

if __name__ == '__main__':
    app.run(debug=True)