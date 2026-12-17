import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import json
import os
from pathlib import Path
from processor import get_photo_files, process_single_photo

CONFIG_FILE = "config.json"

class PhotoOrganizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Organisateur de Photos & Vidéos")
        self.root.geometry("750x850")
        self.root.configure(bg="#f8f9fa") # Light gray background
        
        # Configuration du style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Personnalisation des widgets ttk
        self.style.configure("TFrame", background="#f8f9fa")
        self.style.configure("TLabel", background="#f8f9fa", font=("Segoe UI", 10))
        self.style.configure("TLabelframe", background="#f8f9fa", relief="ridge", bordercolor="#dee2e6")
        self.style.configure("TLabelframe.label", font=("Segoe UI", 12, "bold"), foreground="#495057")
        
        # Styles pour la barre de progression
        self.style.configure("Horizontal.TProgressbar", thickness=20, troughcolor="#dee2e6", background="#2c3e50")
        
        # Variables de contrôle
        self.source_path = tk.StringVar()
        self.dest_path = tk.StringVar()
        self.include_subdirs = tk.BooleanVar(value=True)
        self.naming_mode = tk.StringVar()
        self.stop_requested = False
        self.is_processing = False

        # Charger la configuration initiale
        self.load_config()
        
        self.create_widgets()

    def load_config(self):
        default_config = {"naming_mode": "date"}
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    config = json.load(f)
                    self.naming_mode.set(config.get("naming_mode", "date"))
            except Exception:
                self.naming_mode.set("date")
        else:
            self.naming_mode.set("date")

    def save_config(self):
        config = {"naming_mode": self.naming_mode.get()}
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f)

    def create_widgets(self):
        # Conteneur principal
        main_container = tk.Frame(self.root, bg="#f8f9fa", padx=30, pady=30)
        main_container.pack(fill="both", expand=True)

        # Titre Principal
        title_label = tk.Label(main_container, text="Organisateur de Photos & Vidéos", 
                                font=("Segoe UI", 22, "bold"), bg="#f8f9fa", fg="#212529")
        title_label.pack(pady=(0, 30))

        # Bloc Configuration
        config_frame = tk.LabelFrame(main_container, text=" Paramètres d'importation ", 
                                     font=("Segoe UI", 12, "bold"), bg="#f8f9fa", 
                                     padx=20, pady=20, fg="#495057")
        config_frame.pack(fill="x", pady=10, ipady=10)

        # Source
        tk.Label(config_frame, text="Répertoire Source :", bg="#f8f9fa", font=("Segoe UI", 11)).grid(row=0, column=0, sticky="w", pady=10)
        tk.Entry(config_frame, textvariable=self.source_path, width=45, font=("Segoe UI", 11)).grid(row=0, column=1, padx=10, pady=10)
        tk.Button(config_frame, text="Parcourir", command=self.browse_source, width=12, bg="#e9ecef", relief="flat").grid(row=0, column=2)

        # Destination
        tk.Label(config_frame, text="Répertoire Destination :", bg="#f8f9fa", font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w", pady=10)
        tk.Entry(config_frame, textvariable=self.dest_path, width=45, font=("Segoe UI", 11)).grid(row=1, column=1, padx=10, pady=10)
        tk.Button(config_frame, text="Parcourir", command=self.browse_dest, width=12, bg="#e9ecef", relief="flat").grid(row=1, column=2)

        # Option sous-répertoires
        tk.Checkbutton(config_frame, text="Inclure les sous-répertoires", variable=self.include_subdirs,
                        bg="#f8f9fa", activebackground="#e9ecef", font=("Segoe UI", 11, "bold")).grid(row=2, column=0, columnspan=3, sticky="w", pady=10)

        # Mode de renommage
        tk.Label(config_frame, text="Mode de renommage :", bg="#f8f9fa", font=("Segoe UI", 11)).grid(row=3, column=0, sticky="w", pady=5)
        mode_menu = ttk.Combobox(config_frame, textvariable=self.naming_mode, values=[
            "date", 
            "sequential", 
            "original"
        ], state="readonly", font=("Segoe UI", 11), width=20)
        mode_menu.grid(row=3, column=1, padx=10, pady=5)
        
        help_text = "• date : AAAA-MM-JJ--HH-mm-ss (basé sur EXIF)\n• sequential : Photo_001, Photo_002...\n• original : Conserve le nom d'origine"
        tk.Label(config_frame, text=help_text, bg="#f8f9fa", font=("Segoe UI", 9, "italic"), 
                  fg="#6c757d", justify="left").grid(row=4, column=0, columnspan=3, sticky="w", pady=(0, 10))

        # Cadre Journal d'activité (Style Terminal)
        log_frame = tk.LabelFrame(main_container, text=" Journal d'activité ", 
                                  font=("Segoe UI", 12, "bold"), bg="#f8f9fa", 
                                  padx=10, pady=10, fg="#495057")
        log_frame.pack(fill="both", expand=True, pady=15)

        self.log_text = tk.Text(log_frame, height=6, width=80, font=("Consolas", 10), 
                                 bg="#212529", fg="#f8f9fa", state='disabled', relief="flat")
        self.log_text.pack(fill="both", expand=True)

        # Zone de progression
        progress_container = tk.Frame(main_container, bg="#f8f9fa")
        progress_container.pack(fill="x", pady=(0, 20))

        self.progress_label = tk.Label(progress_container, text="Prêt", font=("Segoe UI", 12, "bold"), 
                                        bg="#f8f9fa", fg="#2c3e50")
        self.progress_label.pack(anchor="w")

        self.progress = ttk.Progressbar(progress_container, orient="horizontal", length=500, mode="determinate", style="Horizontal.TProgressbar")
        self.progress.pack(fill="x")

        # Cadre Actions (Boutons larges et modernes)
        action_frame = tk.Frame(main_container, bg="#f8f9fa")
        action_frame.pack(fill="x", pady=(10, 0))

        self.btn_start = tk.Button(action_frame, text="Lancer l'importation", command=self.start_processing,
                                    bg="#28a745", fg="white", font=("Segoe UI", 12, "bold"), 
                                    padx=30, pady=15, relief="flat", cursor="hand2")
        self.btn_start.pack(side="left", expand=True, fill="x", padx=5)

        self.btn_stop = tk.Button(action_frame, text="Arrêter", command=self.request_stop,
                                   bg="#dc3545", fg="white", font=("Segoe UI", 12, "bold"), 
                                   padx=30, pady=15, relief="flat", state="disabled", cursor="hand2")
        self.btn_stop.pack(side="left", expand=True, fill="x", padx=5)

        self.btn_help = tk.Button(action_frame, text="Aide", command=self.show_help,
                                   bg="#007bff", fg="white", font=("Segoe UI", 12, "bold"), 
                                   padx=30, pady=15, relief="flat", cursor="hand2")
        self.btn_help.pack(side="left", expand=True, fill="x", padx=5)

    def browse_source(self):
        path = filedialog.askdirectory()
        if path: self.source_path.set(path)

    def browse_dest(self):
        path = filedialog.askdirectory()
        if path: self.dest_path.set(path)

    def log(self, message):
        self.log_text.config(state='normal')
        current_lines = self.log_text.get("1.0", "end").splitlines()
        if len(current_lines) >= 5:
            new_content = "\n".join(current_lines[-4:]) + "\n" + message
            self.log_text.delete("1.0", "end")
            self.log_text.insert("1.0", new_content)
        else:
            self.log_text.insert(tk.END, f"{message}\n")
        
        self.log_text.config(state='disabled')
        self.root.update_idletasks()

    def request_stop(self):
        self.stop_requested = True
        self.log("!!! Arrêt demandé...")
        self.btn_stop.config(state="disabled")

    def show_help(self):
        help_text = (
            "Guide d'utilisation :\n\n"
            "1. Source : Sélectionnez le dossier contenant vos photos et vidéos.\n"
            "2. Destination : Sélectionnez le dossier où vous souhaitez classer vos fichiers.\n"
            "3. Sous-répertoires : Cochez cette case pour inclure les dossiers contenus dans la source.\n"
            "4. Mode de renommage :\n"
            "   - date : AAAA-MM-JJ--HH-mm-ss.extension (basé sur EXIF).\n"
            "   - sequential : Photo_001.extension, Photo_002.extension...\n"
            "   - original : Conserve le nom d'origine du fichier.\n"
            "5. Lancer : Cliquez sur 'Lancer l'importation' pour commencer.\n\n"
            "Fonctionnement :\n"
            "- Les photos sont classées par Année / Mois.\n"
            "- Le nom du fichier devient : AAAA-MM-JJ--HH-mm-ss.extension.\n"
            "- Le script lit les métadonnées EXIF des photos pour obtenir la date réelle.\n"
            "- Si le fichier est déjà présent à la destination avec le même contenu, il est ignoré.\n"
            "- Vous pouvez cliquer sur 'Arrêter' à tout moment pour stopper le processus."
        )
        messagebox.showinfo("Aide", help_text)

    def start_processing(self):
        if not self.source_path.get() or not self.dest_path.get():
            messagebox.showwarning("Attention", "Veuillez sélectionner les deux répertoires.")
            return
        
        self.save_config()
        
        self.stop_requested = False
        self.is_processing = True
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.log("Début de l'importation...")
        
        thread = threading.Thread(target=self.process_photos, daemon=True)
        thread.start()

    def process_photos(self):
        src = self.source_path.get()
        dest = self.dest_path.get()
        
        files = get_photo_files(src, self.include_subdirs.get())
        total = len(files)
        
        if total == 0:
            self.log("Aucune photo ou vidéo trouvée.")
            self.root.after(0, lambda: messagebox.showinfo("Info", "Aucune photo ou vidéo trouvée."))
            self.root.after(0, lambda: self.reset_ui())
            return

        for i, file_path in enumerate(files):
            if self.stop_requested:
                self.log("Processus interrompu.")
                break
            
            try:
                result = process_single_photo(file_path, dest, self.naming_mode.get())
                
                if result == "SKIPPED_IN_DEST":
                    self.log(f"[{i+1}/{total}] Ignoré : Déjà destination.")
                elif result == "SKIPPED_IDENTICAL":
                    self.log(f"[{i+1}/{total}] Ignoré : Déjà identique.")
                else:
                    self.log(f"[{i+1}/{total}] Importé : {file_path.name}")
                
                percent = int(((i + 1) / total) * 100)
                self.progress['value'] = percent
                self.progress_label.config(text=f"{percent}%")
            except Exception as e:
                self.log(f"Erreur : {e}")
        
        self.root.after(0, lambda: self.reset_ui())
        if not self.stop_requested:
            self.root.after(0, lambda: messagebox.showinfo("Succès", "Traitement terminé !"))

    def reset_ui(self):
        self.is_processing = False
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled")
        self.progress['value'] = 0
        self.progress_label.config(text="Prêt")
        self.log("Terminé.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PhotoOrganizerApp(root)
    root.mainloop()
