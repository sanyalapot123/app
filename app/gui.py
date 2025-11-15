import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading

from app.logic import ProfileManager, BrowserConfig

def run_app():
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("dark-blue")

    root = ctk.CTk()
    root.title("BrowserSearchAutomator v0.3.2")
    root.geometry("950x600")

    mgr = ProfileManager()

    main = ctk.CTkFrame(root)
    main.pack(fill="both", expand=True, padx=10, pady=10)

    top_bar = ctk.CTkFrame(main)
    top_bar.pack(fill="x", pady=(0, 8))

    list_frame = ctk.CTkScrollableFrame(main)
    list_frame.pack(fill="both", expand=True)

    def refresh():
        # Обновляем номера браузеров (Браузер 1, 2, 3...)
        idx = 1
        for child in list_frame.winfo_children():
            if isinstance(child, BrowserCard):
                child.set_index(idx)
                idx += 1

    def add_browser():
        exe = filedialog.askopenfilename(
            title="Выбери GoogleChromePortable.exe",
            filetypes=[("EXE", "*.exe"), ("All files", "*.*")],
        )
        if not exe:
            return
        browser = mgr.add_browser(exe)
        BrowserCard(list_frame, mgr, browser, refresh).pack(fill="x", pady=5, padx=5)
        refresh()

    ctk.CTkButton(top_bar, text="Добавить браузер", command=add_browser).pack(
        side="left", padx=4
    )

    root.mainloop()


class BrowserCard(ctk.CTkFrame):
    def __init__(self, master, manager: ProfileManager, browser: BrowserConfig, on_change):
        super().__init__(master, fg_color=("gray12", "gray10"))
        self.manager = manager
        self.browser = browser
        self.on_change = on_change
        self.index = 0

        self.columnconfigure(0, weight=1)

        self.header = ctk.CTkFrame(self)
        self.header.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 3))

        self.title_label = ctk.CTkLabel(
            self.header,
            text="Браузер",
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.title_label.pack(side="left", padx=(4, 8))

        ctk.CTkLabel(
            self.header,
            text=self.browser.exe_path,
            text_color=("gray70", "gray60"),
        ).pack(side="left", padx=4)

        btn_bar = ctk.CTkFrame(self.header)
        btn_bar.pack(side="right")

        ctk.CTkButton(
            btn_bar,
            text="Фарм всех профилей",
            command=self.run_all_profiles,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            btn_bar, text="Добавить профиль", command=self.add_profile
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            btn_bar,
            text="Удалить браузер",
            fg_color="#8a3131",
            hover_color="#6e2626",
            command=self.delete_browser,
        ).pack(side="left", padx=4)

        self.profiles_frame = ctk.CTkFrame(self)
        self.profiles_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 6))

        self.refresh_profiles()

    def set_index(self, idx: int):
        self.index = idx
        self.title_label.configure(text=f"Браузер {idx}")

    def refresh_profiles(self):
        for w in self.profiles_frame.winfo_children():
            w.destroy()

        if not self.browser.profiles:
            ctk.CTkLabel(
                self.profiles_frame, text="Профили не добавлены"
            ).pack(anchor="w", padx=4, pady=4)
            return

        for prof in list(self.browser.profiles):
            row = ctk.CTkFrame(self.profiles_frame)
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(row, text=prof, anchor="w").pack(side="left", padx=4)

            btns = ctk.CTkFrame(row)
            btns.pack(side="right")

            ctk.CTkButton(
                btns,
                text="Фарм",
                width=90,
                command=lambda p=prof: self.run_single_profile(p),
            ).pack(side="left", padx=4)

            ctk.CTkButton(
                btns,
                text="Удалить",
                width=90,
                fg_color="#8a3131",
                hover_color="#6e2626",
                command=lambda p=prof: self.remove_profile(p),
            ).pack(side="left", padx=4)

    def add_profile(self):
        folder = filedialog.askdirectory(
            title=(
                "Выбери папку профиля "
                "(User Data/Profile X или GoogleChromePortable/Data/profile)"
            )
        )
        if not folder:
            return
        self.manager.add_profile(self.browser, folder)
        self.refresh_profiles()
        self.on_change()

    def remove_profile(self, prof_path: str):
        self.manager.remove_profile(self.browser, prof_path)
        self.refresh_profiles()
        self.on_change()

    def delete_browser(self):
        from tkinter import messagebox

        if not messagebox.askyesno(
            "Удалить браузер",
            "Удалить этот браузер и все его профили из программы?",
        ):
            return
        self.manager.remove_browser(self.browser)
        self.destroy()
        self.on_change()

    def run_single_profile(self, prof_path: str):
        threading.Thread(
            target=self.manager.farm_profile,
            args=(self.browser, prof_path),
            daemon=True,
        ).start()

    def run_all_profiles(self):
        threading.Thread(
            target=self.manager.farm_browser,
            args=(self.browser, True),
            daemon=True,
        ).start()
