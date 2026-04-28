import requests
from bs4 import BeautifulSoup
from PIL import Image
import os
import re

class ImmoScraper:
    @staticmethod
    def extract_data(url):
        # On utilise un User-Agent pour se faire passer pour un vrai navigateur
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 1. Extraction du vrai titre de la page
            title = soup.title.string if soup.title else "Annonce immobilière"
            title = title.replace('\n', ' ').strip()
            
            # 2. Extraction de la vraie description (Meta Description)
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc and meta_desc.get('content'):
                description = meta_desc['content'].strip()
            else:
                description = "Découvrez les détails de ce bien immobilier directement sur notre site."

            # 3. Tentative d'extraction du prix (recherche de symboles € dans le texte)
            price = "Prix sur demande"
            price_match = re.search(r'(\d[\d\s]*\d)\s*€', soup.get_text())
            if price_match:
                price = f"{price_match.group(1)} €"

            return {
                "title": title[:60], # On coupe si c'est trop long pour Insta
                "description": description,
                "price": price,
                # Image par défaut (le scraping d'images dynamiques nécessite des outils plus complexes)
                "image_url": "https://images.unsplash.com/photo-1560518883-ce09059eeffa?ixlib=rb-4.0.3&auto=format&fit=crop&w=1080&q=80"
            }
        except Exception as e:
            print(f"Erreur de lecture : {e}")
            return {
                "title": "Annonce indisponible",
                "description": "Impossible de lire cette annonce automatiquement.",
                "price": "? €",
                "image_url": "https://via.placeholder.com/1080"
            }

    @staticmethod
    def format_image_for_instagram(image_url, output_path="static/insta_post.jpg"):
        try:
            img_data = requests.get(image_url).content
            with open("temp.jpg", 'wb') as f:
                f.write(img_data)
                
            img = Image.open("temp.jpg").convert("RGB")
            
            # Redimensionnement exact pour Instagram
            img.thumbnail((1080, 1080))
            new_img = Image.new('RGB', (1080, 1080), (20, 20, 20)) # Fond sombre
            new_img.paste(img, ((1080 - img.size[0]) // 2, (1080 - img.size[1]) // 2))
            
            new_img.save(output_path, "JPEG")
            os.remove("temp.jpg")
            return output_path
        except Exception as e:
            print(f"Erreur d'image : {e}")
            return None