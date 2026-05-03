import customtkinter as ctk
from PIL import Image, ImageTk
from game import Game


# запуск гри
def start_game():
    app.destroy()      # закриваємо меню
    game = Game()      # створюємо гру
    game.run()         # запускаємо


ctk.set_appearance_mode("dark")

app = ctk.CTk()
app.geometry("800x600")
app.title("Mars Defender")

# ===== ФОН =====
bg_image = Image.open("1674245920_papik-pro-p-planeta-mars-risunok-24.png").resize((800, 600))
bg_photo = ImageTk.PhotoImage(bg_image)

canvas = ctk.CTkCanvas(app, width=800, height=600, highlightthickness=0)
canvas.pack(fill="both", expand=True)

# малюємо фон
canvas.create_image(0, 0, image=bg_photo, anchor="nw")

# затемнення (ефект атмосфери)
canvas.create_rectangle(0, 0, 800, 600, fill="#1a0000", stipple="gray50")

# ===== ЦЕНТРАЛЬНЕ МЕНЮ =====
frame = ctk.CTkFrame(app, fg_color="#2b0b0b", corner_radius=20)
frame.place(relx=0.5, rely=0.5, anchor="center")

# заголовок
title = ctk.CTkLabel(
    frame,
    text="MARS DEFENDER",
    font=("Arial", 36, "bold"),
    text_color="#ff5c33"
)
title.pack(pady=20)

# кнопка старту
btn_start = ctk.CTkButton(
    frame,
    text="START",
    command=start_game,
    fg_color="#cc3300",
    hover_color="#ff471a"
)
btn_start.pack(pady=10)

# кнопка виходу
btn_exit = ctk.CTkButton(
    frame,
    text="EXIT",
    command=app.quit
)
btn_exit.pack(pady=10)

app.mainloop()