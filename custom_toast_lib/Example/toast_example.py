import tkinter as tk

from Toast import Toast

def show_toast_with_tk_root():
    root = tk.Tk()

    button = tk.Button(
        root,
        text="Покажи уведомление",
        command=lambda: Toast(
            "Записът е успешен!",
            parent=root
        )
    )

    button.pack(padx=30, pady=30)

    root.mainloop()

def show_toast_without_tk_root():
    Toast(
        "Записът е успешен!",
        duration=5000
    )

show_toast_without_tk_root()