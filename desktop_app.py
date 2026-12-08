"""Desktop (Tkinter) interface for the LTE assistant."""

import tkinter as tk
from tkinter import scrolledtext, messagebox

from lte_assistant.engine import LTEAssistant


class LTEAssistantGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Assistant LTE")
        self.root.geometry("800x600")
        self.root.configure(bg="#2b2b2b")
        
        # Initialiser le chatbot
        self.assistant = LTEAssistant()
        
        # Créer l'interface
        self.create_widgets()
        
        # Afficher le message de bienvenue
        self.display_bot_message("Bienvenue dans l'Assistant LTE! Je suis spécialisé dans les technologies LTE et je peux vous aider à comprendre:")
        self.display_bot_message("1. L'architecture LTE (eNodeB, MME, SGW, PGW, etc.)")
        self.display_bot_message("2. Les interfaces radio (Uu, X2, S1, etc.)")
        self.display_bot_message("3. Les bandes de fréquences utilisées")
        self.display_bot_message("4. Les techniques d'accès (OFDMA, SC-FDMA, MIMO)")
        self.display_bot_message("5. Les concepts clés comme le handover, la QoS, etc.")
        self.display_bot_message("Comment puis-je vous aider aujourd'hui?")
    
    def create_widgets(self):
        # Frame principale avec deux colonnes
        main_frame = tk.Frame(self.root, bg="#2b2b2b")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Colonne gauche (chat)
        chat_frame = tk.Frame(main_frame, bg="#2b2b2b")
        chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Zone de chat
        self.chat_display = scrolledtext.ScrolledText(chat_frame, wrap=tk.WORD, 
                                                     bg="#1e1e1e", fg="#ffffff", 
                                                     insertbackground="#ffffff",
                                                     height=20)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.chat_display.config(state=tk.DISABLED)
        
        # Frame pour l'entrée et le bouton
        input_frame = tk.Frame(chat_frame, bg="#2b2b2b")
        input_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Zone de saisie
        self.user_input = tk.Entry(input_frame, width=50, bg="#3c3c3c", fg="#ffffff", 
                                  insertbackground="#ffffff")
        self.user_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.user_input.bind("<Return>", self.send_message)
        self.user_input.focus_set()
        
        # Bouton d'envoi
        send_button = tk.Button(input_frame, text="Envoyer", command=self.send_message,
                               bg="#4a90e2", fg="#ffffff", activebackground="#357abd")
        send_button.pack(side=tk.RIGHT)
        
        # Colonne droite (sujets rapides)
        topics_frame = tk.LabelFrame(main_frame, text="Sujets rapides", 
                                   bg="#2b2b2b", fg="#ffffff", width=200)
        topics_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        # Catégories de sujets
        categories = [
            ("Architecture", [
                "Qu'est-ce qu'un eNodeB?",
                "Expliquer le rôle du MME",
                "Architecture générale LTE"
            ]),
            ("Interfaces", [
                "Interface X2",
                "Interface S1",
                "Interfaces du réseau cœur"
            ]),
            ("Fréquences", [
                "Bandes LTE au Maroc",
                "Différence entre FDD et TDD",
                "Bandes de fréquences basses"
            ]),
            ("Techniques d'accès", [
                "OFDMA vs SC-FDMA",
                "Comment fonctionne le MIMO",
                "Agrégation de porteuses"
            ]),
            ("Concepts", [
                "Processus de handover",
                "QoS en LTE",
                "Scheduling des ressources"
            ])
        ]
        
        for i, (category, topics) in enumerate(categories):
            category_frame = tk.LabelFrame(topics_frame, text=category, 
                                         bg="#2b2b2b", fg="#ffffff",
                                         font=("Arial", 9, "bold"))
            category_frame.pack(fill=tk.X, padx=5, pady=5)
            
            for topic in topics:
                btn = tk.Button(category_frame, text=topic, 
                               command=lambda t=topic: self.quick_question(t),
                               anchor="w", width=25,
                               bg="#e0e0e0", fg="#000000", 
                               activebackground="#0078d4", activeforeground="#ffffff",
                               relief="raised", bd=2,
                               font=("Arial", 8, "bold"),
                               wraplength=180,
                               justify="left",
                               highlightcolor="#000000",
                               highlightbackground="#e0e0e0",
                               highlightthickness=1)
                btn.pack(fill=tk.X, padx=2, pady=2)
        
        save_button = tk.Button(topics_frame, text="Sauvegarder la conversation", 
                               command=self.save_conversation,
                               bg="#e0e0e0", fg="#000000",
                               activebackground="#0078d4", activeforeground="#ffffff",
                               relief="raised", bd=2,
                               font=("Arial", 9, "bold"))
        save_button.pack(pady=10)
    
    def display_bot_message(self, message):
        """Affiche un message du bot dans la zone de chat"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "Assistant LTE: ", "bot_tag")
        self.chat_display.insert(tk.END, message + "\n\n")
        self.chat_display.tag_configure("bot_tag", foreground="#4a90e2", font=("Arial", 10, "bold"))
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def display_user_message(self, message):
        """Affiche un message de l'utilisateur dans la zone de chat"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "Vous: ", "user_tag")
        self.chat_display.insert(tk.END, message + "\n\n")
        self.chat_display.tag_configure("user_tag", foreground="#5cb85c", font=("Arial", 10, "bold"))
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def send_message(self, event=None):
        """Envoie le message de l'utilisateur au chatbot et affiche la réponse"""
        message = self.user_input.get().strip()
        if not message:
            return
        
        # Afficher le message de l'utilisateur
        self.display_user_message(message)
        
        # Vider la zone de saisie
        self.user_input.delete(0, tk.END)
        
        # Obtenir la réponse du chatbot
        response = self.assistant.process_query(message)
        
        # Afficher la réponse du bot
        self.display_bot_message(response)
    
    def quick_question(self, question):
        """Pose une question rapide prédéfinie"""
        self.user_input.delete(0, tk.END)
        self.user_input.insert(0, question)
        self.send_message()
    
    def save_conversation(self):
        """Sauvegarde la conversation"""
        try:
            result = self.assistant.save_conversation()
            messagebox.showinfo("Sauvegarde", result)
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de sauvegarder la conversation: {str(e)}")


def main():
    root = tk.Tk()
    app = LTEAssistantGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
