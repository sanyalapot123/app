import os, time, random, threading
from dataclasses import dataclass, field
from typing import List

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

QUERIES = [
    "погода сегодня", "новости", "фото кошек", "bmw авто", "цветок роза",
    "как сварить рис", "река волга", "фаза луны", "как собрать пк",
    "интересные факты", "игры онлайн", "карта мира", "история города",
    "рецепт борща", "лучшие ноутбуки", "музыка 2024", "аниме онлайн",
    "python примеры", "математика формулы", "история космоса"
]

@dataclass
class BrowserConfig:
    exe_path: str
    profiles: List[str] = field(default_factory=list)

class ProfileManager:
    def __init__(self):
        self.browsers: List[BrowserConfig] = []

    def add_browser(self, exe_path: str) -> BrowserConfig:
        b = BrowserConfig(exe_path=exe_path)
        self.browsers.append(b)
        return b

    def remove_browser(self, browser: BrowserConfig):
        if browser in self.browsers:
            self.browsers.remove(browser)

    def add_profile(self, browser: BrowserConfig, profile_folder: str):
        browser.profiles.append(profile_folder)

    def remove_profile(self, browser: BrowserConfig, profile_folder: str):
        if profile_folder in browser.profiles:
            browser.profiles.remove(profile_folder)

    def _resolve_profile(self, folder: str):
        folder = os.path.abspath(folder)
        base = os.path.basename(folder)
        parent = os.path.basename(os.path.dirname(folder)).lower()

        # Portable: .../GoogleChromePortable/Data/profile
        if base.lower() == "profile" and parent == "data":
            user_data = folder
            if os.path.isdir(os.path.join(user_data, "Default")):
                return user_data, "Default"
            profs = [
                d for d in os.listdir(user_data)
                if os.path.isdir(os.path.join(user_data, d))
                and d.lower().startswith("profile")
            ]
            return user_data, (sorted(profs)[0] if profs else "Default")

        # .../User Data/Profile X  или  .../User Data/Default
        if base.lower().startswith("profile") or base.lower() == "default":
            return os.path.dirname(folder), base

        # .../User Data
        if base.lower() == "user data":
            user_data = folder
            if os.path.isdir(os.path.join(user_data, "Default")):
                return user_data, "Default"
            return user_data, "Profile 1"

        # fallback: считаем, что это user-data с Default
        return folder, "Default"

    def _mk_options(self, exe, user_data, profile_dir, mobile: bool = False):
        opts = Options()
        opts.binary_location = exe
        opts.add_argument(f"--user-data-dir={user_data}")
        opts.add_argument(f"--profile-directory={profile_dir}")
        opts.add_argument("--no-first-run")
        opts.add_argument("--no-default-browser-check")
        opts.add_argument("--disable-popup-blocking")
        opts.add_argument("--disable-extensions")
        opts.add_argument("--remote-allow-origins=*")
        opts.add_argument("--lang=ru")
        if mobile:
            opts.add_experimental_option("mobileEmulation", {"deviceName": "Pixel 7"})
        return opts

    def _run_queries(self, driver, n_queries: int):
        for _ in range(n_queries):
            q = random.choice(QUERIES)
            driver.get("https://www.google.com/search?q=" + q)
            # ускоренный фарм: ~1 сек с лёгким рандомом
            time.sleep(random.uniform(0.8, 1.3))

    def _do_searches_for_profile(self, exe, profile_folder):
        user_data, profile_dir = self._resolve_profile(profile_folder)
        driver_path = ChromeDriverManager().install()

        # desktop 30
        desk = webdriver.Chrome(
            service=Service(driver_path),
            options=self._mk_options(exe, user_data, profile_dir, mobile=False),
        )
        self._run_queries(desk, 30)
        desk.quit()

        # mobile 20
        mob = webdriver.Chrome(
            service=Service(driver_path),
            options=self._mk_options(exe, user_data, profile_dir, mobile=True),
        )
        self._run_queries(mob, 20)
        mob.quit()

    def farm_profile(self, browser: BrowserConfig, profile_folder: str):
        self._do_searches_for_profile(browser.exe_path, profile_folder)

    def farm_browser(self, browser: BrowserConfig, parallel: bool = True):
        if not browser.profiles:
            return
        if parallel:
            threads = []
            for p in browser.profiles:
                t = threading.Thread(
                    target=self._do_searches_for_profile,
                    args=(browser.exe_path, p),
                )
                t.start()
                threads.append(t)
            for t in threads:
                t.join()
        else:
            for p in browser.profiles:
                self._do_searches_for_profile(browser.exe_path, p)
