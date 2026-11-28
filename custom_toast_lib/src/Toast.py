"""Модул Toast — кратки плаващи уведомления за Tkinter (български).

Този модул предоставя класа Toast, който позволява показване на кратки
уведомления в долния десен ъгъл на екрана. Ако няма подаден parent,
Toast създава временен скрит tk.Tk() root и стартира собствен event loop
(т.е. функционира в една нишка и може да блокира извикващия код докато
не се затвори уведомлението). Ако е подаден parent, toast-а се създава
в рамките на съществуващия GUI и не блокира.

Примери:
    from Toast import Toast
    Toast("Тестово съобщение", duration=2000)

Забележки:
    - За приложения, които вече имат Tk() root, препоръчително е да подавате parent
      за да избегнете стартиране на допълнителен event loop.
    - destroy() е idempotent и безопасно може да бъде извикан няколко пъти.
"""

import tkinter as tk


class Toast:
    """Показва кратко плаващо уведомление (toast) в Tkinter.

    Toast създава безрамков Toplevel прозорец, позициониран в долния десен
    ъгъл на екрана. Уведомлението съдържа един Label с конфигурируеми
    цветове, шрифт и отстъпи и се затваря автоматично след зададеното
    време (duration).

    Attributes:
        window (tk.Toplevel): Toplevel прозорецът, който представлява toast-а.
        label (tk.Label): Label контролът, съдържащ текста на уведомлението.
        _parent (tk.Misc): Родителският widget или временен Tk root, ако е създаден.
        _owns_root (bool): True ако Toast е създал временен Tk root.
        _destroyed (bool): Флаг за вече унищожен toast (действа idempotent).
        _after_id (Optional[int|str]): Идентификатор на планираното callback за автоматично затваряне.
    """

    def __init__(
        self,
        message: str,
        parent: tk.Misc | None = None,
        duration: int = 3000,
        bg: str = "#333333",
        fg: str = "white",
        font=("Segoe UI", 10, "bold"),
        padx: int = 15,
        pady: int = 8,
        margin_right: int = 20,
        margin_bottom: int = 50,
        topmost: bool = True,
    ):
        """Инициализира и показва уведомлението.

        Args:
            message (str): Текстът, който ще бъде показан в уведомлението.
            parent (tk.Misc | None, optional): Родителски widget. Ако е None,
                Toast създава временен скрит tk.Tk() root и стартира собствен
                event loop (това ще блокира извикващия поток докато уведомлението
                не бъде затворено). Ако е подаден parent, toast-а се създава
                чрез parent.after(0, ...) и не блокира.
            duration (int, optional): Продължителност в милисекунди преди автоматично затваряне.
                По подразбиране 3000 (3 секунди).
            bg (str, optional): Фонов цвят за Label. Приема hex или имена на цветове.
            fg (str, optional): Цвят на текста.
            font (tuple|str, optional): Шрифт за текста, подаден към tk.Label.
            padx (int, optional): Хоризонтален padding за Label.
            pady (int, optional): Вертикален padding за Label.
            margin_right (int, optional): Отстъп от дясната страна на екрана.
            margin_bottom (int, optional): Отстъп от долната страна на екрана.
            topmost (bool, optional): Ако е True, прозорецът ще бъде винаги
                над другите (attribute "-topmost").

        Notes:
            - В режим без parent: този метод ще блокира докато уведомлението не се
              затвори (т.е. parent.mainloop() се извиква вътре в конструктора).
            - Извиквайте destroy() когато е нужно да затворите уведомлението по-рано.
        """
        self._owns_root = False
        self._destroyed = False

        self._message = message
        self._duration = duration
        self._bg = bg
        self._fg = fg
        self._font = font
        self._padx = padx
        self._pady = pady
        self._margin_right = margin_right
        self._margin_bottom = margin_bottom
        self._topmost = topmost

        # Ако няма parent, създаваме собствен временен root
        if parent is None:
            self._parent = tk.Tk()
            self._parent.withdraw()
            self._owns_root = True
        else:
            self._parent = parent

        # Създаваме прозореца — ако имаме parent и той поддържа after(),
        # искаме да създадем в GUI нишката, без да блокираме извикващия код.
        if parent is not None:
            try:
                self._parent.after(0, self._create_window)
            except Exception:
                self._create_window()
        else:
            # Няма parent: създаваме прозореца и стартираме mainloop (блокиращо)
            self._create_window()

        # Ако сами сме създали root, стартираме event loop (блокиращо)
        if self._owns_root:
            self._parent.wait_window(self.window)

    def _create_window(self) -> None:
        """Създава Toplevel прозореца и Label-a. Трябва да се вика от GUI нишката.

        Тук се правят UI-операциите: създаване на tk.Toplevel, Label, позициониране
        и насрочване на автоматичното затваряне.
        """
        self.window = tk.Toplevel(self._parent)
        self.window.overrideredirect(True)
        if self._topmost:
            try:
                self.window.attributes("-topmost", True)
            except Exception:
                pass

        self.label = tk.Label(
            self.window,
            text=self._message,
            bg=self._bg,
            fg=self._fg,
            font=self._font,
            padx=self._padx,
            pady=self._pady,
            relief="solid",
            bd=1,
        )
        self.label.pack()

        # позиционираме
        self.window.update_idletasks()
        self._position(self._margin_right, self._margin_bottom)

        # автоматично затваряне
        try:
            self._after_id = self.window.after(self._duration, self.destroy)
        except Exception:
            self._after_id = None

    def _position(
        self,
        margin_right: int,
        margin_bottom: int,
    ) -> None:
        """Позиционира toast-а в долния десен ъгъл на екрана.

        Args:
            margin_right (int): Отстояние от дясната страна на екрана в пиксели.
            margin_bottom (int): Отстояние от долната страна на екрана в пиксели.

        Returns:
            None
        """

        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()

        width = self.window.winfo_reqwidth()
        height = self.window.winfo_reqheight()

        x = screen_width - width - margin_right
        y = screen_height - height - margin_bottom

        self.window.geometry(f"+{x}+{y}")

    def destroy(self) -> None:
        """Унищожава toast уведомлението и освобождава ресурсите.

        Методът е idempotent — може да бъде извикан няколко пъти безопасно.
        Ако toast е създал временен Tk root, и той ще бъде унищожен.

        Returns:
            None
        """

        if self._destroyed:
            return

        self._destroyed = True

        try:
            if hasattr(self, "window") and self.window.winfo_exists():
                self.window.destroy()
        except tk.TclError:
            # Игнориране на грешки свързани с вече затворени/недостъпни прозорци
            pass

        # Ако root е създаден от Toast, унищожаваме и него
        if self._owns_root:
            try:
                if hasattr(self, "_parent") and self._parent.winfo_exists():
                    self._parent.destroy()
            except tk.TclError:
                pass
