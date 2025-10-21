import tkinter as tk
from tkinter import scrolledtext, messagebox
from dialogues import dialogues
from dictionary import dictionary
import playsound
import threading

class PlantHelperApp:
    
    #UX related things, such as colors, buttons and different screens
    def __init__(self, root):
        self.root = root
        self.root.title("🌱 Plant Helper – A Language Challenge")
        self.root.geometry("500x600")
        self.root.configure(bg="#e6f5ea")

        self.current_dialogue = 0
        self.hint_requested = False
        self.user_message_count = 0  

        #START SCREEN
        self.start_frame = tk.Frame(root, bg="#c1dac7")
        self.start_frame.pack(fill=tk.BOTH, expand=True)

        title = tk.Label(
            self.start_frame,
            text="🌱 Plant Helper – A Language Challenge 🌿",
            font=("Arial Rounded MT Bold", 18),
            bg="#61bf7a",
            fg="#000000"
        )
        title.pack(pady=(80, 10))

        #emoji start screen
        self.plant_stages = ["🌱", "🌿", "🌳"]
        self.plant_label = tk.Label(self.start_frame, text="🌱", font=("Arial", 50), bg="#c1dac7")
        self.plant_label.pack(pady=20)
        self.animate_emoji_plant(0)

        #instruction text on the start screen 
        instructions = tk.Label(
            self.start_frame,
            text=(
                "Houveu phouveu! \n\n"
                "💬 Try to guess what a little plant is asking for\n"
                "🔤 Guess and type the English word of what the plant needs\n"
                "📖 The dictionary will unlock after 3 messages\n"
                "❓ Type 'hint' if you’re stuck\n\n"
                "Help your plant grow by understanding it 🌿"
            ),
            font=("Arial", 12),
            bg="#61bf7a",
            justify="center"
        )
        instructions.pack(pady=10)

        #start button
        start_button = tk.Button(
            self.start_frame,
            text="Start Game",
            command=self.start_game,
            bg="#228B22",     
            fg="black",       
            font=("Arial", 12, "bold"),
            width=15
        )
        start_button.pack(pady=20)

        #CHAT SCREEN
        self.chat_frame = tk.Frame(root, bg="#e6f5ea")

        self.chat_area = scrolledtext.ScrolledText(
            self.chat_frame,
            wrap=tk.WORD,
            state="disabled",
            bg="#f0fff4",
            font=("Arial", 11),
            bd=0,
            padx=10,
            pady=10
        )
        self.chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        #color tags for users
        self.chat_area.tag_configure("plant", foreground="#000000") 
        self.chat_area.tag_configure("user", foreground="#145a32")  

        #input frame
        self.entry_frame = tk.Frame(self.chat_frame, bg="#e6f5ea")
        self.entry_frame.pack(fill=tk.X, padx=10, pady=10)

        self.entry = tk.Entry(self.entry_frame, font=("Arial", 12))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.entry.bind("<Return>", lambda event: self.send_message())

        self.send_button = tk.Button(
            self.entry_frame,
            text="Send",
            command=self.send_message,
            bg="#53a36a",
            fg="white",
            font=("Arial", 11)
        )
        self.send_button.pack(side=tk.LEFT)

        #top buttons
        self.top_frame = tk.Frame(self.chat_frame, bg="#e6f5ea")
        self.top_frame.pack(side=tk.TOP, fill=tk.X, pady=(5, 0))

        #dictionary button
        self.dict_button = tk.Button(
            self.top_frame,
            text="📖 Dictionary (Locked)",
            state="disabled",
            command=self.show_dictionary,
            bg="#b4e6c1",
            font=("Arial", 10)
        )
        self.dict_button.pack(side=tk.LEFT, padx=(10, 0))

        #quit button
        self.quit_button = tk.Button(
            self.top_frame,
            text="Quit",
            command=self.root.destroy,
            bg="#f5a3a3",
            font=("Arial", 10)
        )
        self.quit_button.pack(side=tk.RIGHT, padx=(0, 10))

    #FUNCTIONS
    #animated plant emoji
    def animate_emoji_plant(self, stage):
        self.plant_label.config(text=self.plant_stages[stage])
        next_stage = (stage + 1) % len(self.plant_stages)
        self.root.after(1000, self.animate_emoji_plant, next_stage)

    #moving from start screen to chat screen
    def start_game(self):
        self.start_frame.pack_forget()
        self.chat_frame.pack(fill=tk.BOTH, expand=True)
        self.add_message("🌱", "Houuu! Kaukheu shouneu aulout?", align="left")
        self.next_dialogue()

    #display messages
    def add_message(self, sender, text, align="left"):
        self.chat_area.config(state="normal")
        indent = 5 if align == "left" else 25
        message = f"{sender}:\n{' ' * indent}{text}\n\n"
        tag = "plant" if sender == "🌱" else "user"
        self.chat_area.insert(tk.END, message, tag)
        self.chat_area.config(state="disabled")
        self.chat_area.yview(tk.END)

    #dictionary popup
    def show_dictionary(self):
        dictionary_text = "\n".join([f"{k} → {v}" for k, v in dictionary.items()])
        messagebox.showinfo("Mouthasaukha Dictionary", dictionary_text)

    #user sending message to the plant
    def send_message(self):
        user_input = self.entry.get().strip().lower()
        if not user_input:
            return
        self.add_message("💬 You", user_input, align="right")
        self.entry.delete(0, tk.END)

        self.user_message_count += 1
        self.check_unlock_dictionary()

        #detect if user wants to open dictionary + check if user has access
        if user_input == "dictionary":
            if self.dict_button["state"] == "disabled":
                self.add_message("🌱", "Hmm... you can't access that yet 🌿", align="left")
                return
            else:
                self.show_dictionary()
                return

        #detect, if user wants a hint
        if user_input == "hint":
            self.give_hint()
            return

        # Otherwise: treat as a guess
        self.handle_guess(user_input)

    #after three messages unlock dictionary for the user
    def check_unlock_dictionary(self):
        if self.user_message_count >= 3 and self.dict_button["state"] == "disabled":
            self.dict_button.config(text="📖 Dictionary", state="normal")
            self.add_message("🌱", "You’ve earned access to the dictionary! 🌿", align="left")

    #chek if the guess is correct
    def handle_guess(self, user_input):
        dialog = dialogues[self.current_dialogue]
        correct_answer = dialog["need"]

        if user_input == correct_answer:
            self.add_message("🌱", "Khauthouus! (˶ᵔ ᵕ ᵔ˶)", align="left")
            threading.Thread(target=self.play_happy_sound, args=(correct_answer,)).start()

            self.current_dialogue += 1
            self.hint_requested = False

            if self.current_dialogue < len(dialogues):
                self.root.after(1500, self.next_dialogue)
            else:
                self.root.after(1500, lambda: self.add_message("🌱",
                    "Khauthous ouvoustheu 💚", align="left"))
        else:
            self.add_message("🌱", "Voureu oushoueu :()", align="left")

    #play a specific sound if guess was correct and plant's need was fullfilled
    def play_happy_sound(self, need_type):
        try:
            if need_type == "water":
                playsound.playsound("sounds/water.mp3")
            elif need_type == "light":
                playsound.playsound("sounds/light.mp3")
        except:
            pass

    #give a hint for the user when requested
    def give_hint(self):
        dialog = dialogues[self.current_dialogue]
        self.add_message("🌱", f"Hint: {dialog['hint']}", align="left")
        self.hint_requested = True

    #move to the next dialoue
    def next_dialogue(self):
        if self.current_dialogue < len(dialogues):
            msg = dialogues[self.current_dialogue]["mouthasaukha"]
            self.add_message("🌱", msg, align="left")

#MAIN
if __name__ == "__main__":
    root = tk.Tk()
    app = PlantHelperApp(root)
    root.mainloop()
