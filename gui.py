import customtkinter as ctk

from tkinter import filedialog, messagebox

from crawler import start_crawler

# aparência
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# janela
app = ctk.CTk()
app.title("JoomBot")
app.geometry("700x720")
app.resizable(False, False)

# =========================
# TÍTULO
# =========================

label_title = ctk.CTkLabel(
    app,
    text="JOOM BOT",
    font=("Arial", 32, "bold")
)
label_title.pack(pady=20)

# =========================
# TIPO BUSCA
# =========================

search_mode = ctk.StringVar(value="image")

mode_menu = ctk.CTkOptionMenu(
    app,
    values=["image", "text"],
    variable=search_mode,
    width=300
)
mode_menu.pack(pady=10)

# =========================
# IMAGEM
# =========================

image_entry = ctk.CTkEntry(
    app,
    placeholder_text="Caminho da imagem",
    width=500,
    height=40
)
image_entry.pack(pady=10)


def select_image():
    file_path = filedialog.askopenfilename(
        filetypes=[
            ("Imagens", "*.png *.jpg *.jpeg")
        ]
    )

    if file_path:
        image_entry.delete(0, "end")
        image_entry.insert(0, file_path)


button_image = ctk.CTkButton(
    app,
    text="Selecionar Imagem",
    command=select_image,
    width=300,
    height=40
)
button_image.pack(pady=5)

# =========================
# TEXTO
# =========================

text_entry = ctk.CTkEntry(
    app,
    placeholder_text="Nome do produto",
    width=500,
    height=40
)
text_entry.pack(pady=10)

# =========================
# PREÇO MÁXIMO
# =========================

price_entry = ctk.CTkEntry(
    app,
    placeholder_text="Preço máximo",
    width=500,
    height=40
)
price_entry.pack(pady=10)

# =========================
# QUANTIDADE PARA COTAÇÃO
# =========================

quantity_entry = ctk.CTkEntry(
    app,
    placeholder_text="Quantidade para cotação",
    width=500,
    height=40
)
quantity_entry.pack(pady=10)

# =========================
# KEYWORDS
# =========================

keywords_entry = ctk.CTkEntry(
    app,
    placeholder_text="Digite as keywords separadas por vírgula",
    width=500,
    height=40
)
keywords_entry.pack(pady=10)

# =========================
# BOTÃO INICIAR
# =========================

def start_search():
    mode = search_mode.get()
    image_path = image_entry.get().strip()
    search_text = text_entry.get().strip()
    max_price = price_entry.get().strip()
    quantity_text = quantity_entry.get().strip()

    if not max_price:
        messagebox.showerror(
            "Erro",
            "Por favor, insira um preço máximo."
        )
        return

    try:
        quantity = int(quantity_text)
        if quantity <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror(
            "Erro",
            "Informe uma quantidade inteira maior que zero."
        )
        return

    keywords = keywords_entry.get()
    keywords_list = [
        keyword.strip().lower()
        for keyword in keywords.split(",")
        if keyword.strip()
    ]

    print("Modo:", mode)
    print("Imagem:", image_path)
    print("Texto:", search_text)
    print("Preço:", max_price)
    print("Quantidade para cotação:", quantity)
    print("Keywords:", keywords_list)

    # chama crawler; quantidade é o sexto argumento
    start_crawler(
        mode,
        image_path,
        search_text,
        max_price,
        keywords_list,
        quantity
    )


start_button = ctk.CTkButton(
    app,
    text="INICIAR BUSCA",
    command=start_search,
    width=400,
    height=50,
    font=("Arial", 18, "bold")
)
start_button.pack(pady=25)

# iniciar app
app.mainloop()
