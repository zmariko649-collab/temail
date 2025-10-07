import os
import time
import requests
import random
import json
from datetime import datetime

class EmailGenerator:
    def __init__(self):
        self.base_url = "https://api.mail.tm"
        self.current_email = None
        self.headers = None
        
    def clear_screen(self):
        os.system("clear" if os.name == "posix" else "cls")
    
    def show_banner(self):
        print("\033[1;36m╔══════════════════════════════════════════════════╗")
        print("║           📧 EMAIL GENERATOR TOOL v2.0           ║")
        print("║   Créé par \033[1;33mGHOSTZ223 (Zoumana Mariko)\033[1;36m          ║")
        print("╚══════════════════════════════════════════════════╝\033[0m")
    
    def loading_animation(self, duration=1.5):
        print("\n\033[1;34mChargement", end="")
        for _ in range(5):
            time.sleep(duration/5)
            print(".", end="", flush=True)
        print("\033[0m\n")
    
    def get_domains(self):
        try:
            response = requests.get(f"{self.base_url}/domains")
            domains = response.json()["hydra:member"]
            return [domain["domain"] for domain in domains]
        except Exception as e:
            print(f"\033[1;31m❌ Erreur lors de la récupération des domaines: {e}\033[0m")
            return ["mail.tm"]  # Domaine par défaut
    
    def generate_username(self):
        prefixes = ["ghost", "shadow", "phantom", "stealth", "cyber"]
        return f"{random.choice(prefixes)}{random.randint(1000,9999)}"
    
    def create_account(self):
        try:
            domains = self.get_domains()
            domain = random.choice(domains)
            login = self.generate_username()
            email = f"{login}@{domain}"
            password = f"GhostPass{random.randint(1000,9999)}"
            
            # Création du compte
            account_data = {
                "address": email, 
                "password": password
            }
            response = requests.post(f"{self.base_url}/accounts", json=account_data)
            
            if response.status_code in [200, 201]:
                # Récupération du token
                token_response = requests.post(f"{self.base_url}/token", json={
                    "address": email, 
                    "password": password
                })
                
                if token_response.status_code == 200:
                    token = token_response.json()["token"]
                    headers = {"Authorization": f"Bearer {token}"}
                    
                    print(f"\n\033[1;32m✅ Compte créé avec succès!\033[0m")
                    print(f"📧 \033[1;36mEmail: {email}\033[0m")
                    print(f"🔑 \033[1;33mMot de passe: {password}\033[0m")
                    
                    self.current_email = email
                    self.headers = headers
                    return headers, email
                else:
                    print("\033[1;31m❌ Erreur lors de l'authentification\033[0m")
            else:
                print("\033[1;31m❌ Erreur lors de la création du compte\033[0m")
                
        except Exception as e:
            print(f"\033[1;31m❌ Erreur: {e}\033[0m")
        
        return None, None

    def check_messages(self, delete=False, max_messages=10):
        if not self.headers:
            print("\033[1;31m❌ Aucun compte email actif\033[0m")
            return
        
        try:
            response = requests.get(f"{self.base_url}/messages", headers=self.headers)
            inbox = response.json()
            total = inbox["hydra:totalItems"]
            
            print(f"\n📥 Messages reçus: {total}")
            
            if total > 0:
                messages = inbox["hydra:member"][:max_messages]  # Limiter l'affichage
                for i, msg in enumerate(messages, 1):
                    msg_id = msg["id"]
                    message_response = requests.get(f"{self.base_url}/messages/{msg_id}", headers=self.headers)
                    message = message_response.json()
                    
                    print(f"\n{'═'*50}")
                    print(f"📨 Message {i}/{len(messages)}")
                    print(f"🔸 Sujet: {message.get('subject', 'Sans objet')}")
                    print(f"🔸 Expéditeur: {message.get('from', {}).get('address', 'Inconnu')}")
                    print(f"🔸 Reçu le: {self.format_date(message.get('createdAt', ''))}")
                    
                    # Afficher un aperçu du contenu
                    text_content = message.get('text', 'Aucun contenu texte')
                    preview = text_content[:200] + "..." if len(text_content) > 200 else text_content
                    print(f"🔸 Aperçu:\n{preview}")
                    
                    if delete:
                        requests.delete(f"{self.base_url}/messages/{msg_id}", headers=self.headers)
                        print("🗑️ \033[1;31mMessage supprimé\033[0m")
            else:
                print("📭 Aucun message pour le moment.")
                
        except Exception as e:
            print(f"\033[1;31m❌ Erreur: {e}\033[0m")

    def format_date(self, date_string):
        try:
            if date_string:
                date_obj = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
                return date_obj.strftime("%d/%m/%Y à %H:%M")
        except:
            return date_string

    def auto_watch(self, interval=30):
        if not self.headers:
            print("\033[1;31m❌ Aucun compte email actif\033[0m")
            return
            
        print(f"\n🔄 Surveillance des messages toutes les {interval} secondes (Ctrl+C pour quitter)...")
        try:
            while True:
                response = requests.get(f"{self.base_url}/messages", headers=self.headers)
                total = response.json()["hydra:totalItems"]
                
                if total > 0:
                    print(f"\n🎯 \033[1;32mNouveau message détecté! Total: {total}\033[0m")
                    self.check_messages()
                    print(f"\n🔄 Reprise de la surveillance...")
                else:
                    print(f"⏳ Aucun nouveau message... prochaine vérification dans {interval}s")
                
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n\n⏹️ Surveillance arrêtée")

    def save_messages(self, filename="messages.txt"):
        if not self.headers:
            print("\033[1;31m❌ Aucun compte email actif\033[0m")
            return
            
        try:
            response = requests.get(f"{self.base_url}/messages", headers=self.headers)
            total = response.json()["hydra:totalItems"]
            
            if total > 0:
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(f"SAUVEGARDE DES MESSAGES - {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
                    f.write(f"Email: {self.current_email}\n")
                    f.write("="*60 + "\n\n")
                    
                    for msg in response.json()["hydra:member"]:
                        msg_id = msg["id"]
                        message_response = requests.get(f"{self.base_url}/messages/{msg_id}", headers=self.headers)
                        message = message_response.json()
                        
                        f.write(f"📨 Sujet: {message.get('subject', 'Sans objet')}\n")
                        f.write(f"👤 Expéditeur: {message.get('from', {}).get('address', 'Inconnu')}\n")
                        f.write(f"📅 Reçu le: {self.format_date(message.get('createdAt', ''))}\n")
                        f.write(f"📝 Contenu:\n{message.get('text', 'Aucun contenu')}\n")
                        f.write("-" * 50 + "\n\n")
                
                print(f"\n✅ Messages sauvegardés dans '{filename}'")
            else:
                print("\n📭 Aucun message à sauvegarder")
                
        except Exception as e:
            print(f"\033[1;31m❌ Erreur lors de la sauvegarde: {e}\033[0m")

    def show_menu(self):
        print("\n\033[1;35m📋 MENU PRINCIPAL\033[0m")
        print("\033[1;32m1️⃣\033[0m Vérifier les messages")
        print("\033[1;32m2️⃣\033[0m Surveillance automatique")
        print("\033[1;32m3️⃣\033[0m Sauvegarder les messages")
        print("\033[1;32m4️⃣\033[0m Supprimer les messages après lecture")
        print("\033[1;32m5️⃣\033[0m Changer d'adresse email")
        print("\033[1;32m6️⃣\033[0m Informations du compte")
        print("\033[1;31m0️⃣ Quitter\033[0m")

    def show_account_info(self):
        if self.current_email:
            print(f"\n\033[1;36m📊 INFORMATIONS DU COMPTE\033[0m")
            print(f"📧 Email: {self.current_email}")
            try:
                response = requests.get(f"{self.base_url}/messages", headers=self.headers)
                total = response.json()["hydra:totalItems"]
                print(f"📥 Messages: {total}")
            except:
                print("📥 Messages: Indisponible")
        else:
            print("\033[1;31m❌ Aucun compte actif\033[0m")

    def run(self):
        self.clear_screen()
        self.show_banner()
        self.loading_animation()
        
        # Créer un compte initial
        self.create_account()
        
        while True:
            self.show_menu()
            choice = input("\n👉 \033[1;36mChoix: \033[0m").strip()

            if choice == "1":
                self.check_messages()
            elif choice == "2":
                try:
                    interval = int(input("Intervalle (secondes) [30]: ") or "30")
                    self.auto_watch(interval)
                except ValueError:
                    print("\033[1;31m❌ Intervalle invalide\033[0m")
            elif choice == "3":
                filename = input("Nom du fichier [messages.txt]: ") or "messages.txt"
                self.save_messages(filename)
            elif choice == "4":
                self.check_messages(delete=True)
            elif choice == "5":
                self.create_account()
            elif choice == "6":
                self.show_account_info()
            elif choice == "0":
                print("\n\033[1;33m👋 Merci d'avoir utilisé Email Generator. À bientôt!\033[0m")
                break
            else:
                print("\033[1;31m❌ Option invalide. Veuillez réessayer.\033[0m")

# Lancement de l'application
if __name__ == "__main__":
    app = EmailGenerator()
    app.run()
