# -*- coding: utf-8 -*-
"""pinterest_signup.py — ouvre Pinterest (Chrome visible) pour le captcha.
L'utilisateur complète l'inscription, puis on sauvegarde les cookies."""
from playwright.sync_api import sync_playwright
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=False)
    ctx = b.new_context(locale="fr-FR")
    pg = ctx.new_page()
    pg.goto("https://fr.pinterest.com/", wait_until="domcontentloaded")
    print("Complète le captcha/inscription dans la fenêtre Chrome, puis reviens ici.")
    input("Appuie sur Entrée quand c'est fait…")
    ctx.storage_state(path=str(ROOT/"pinterest_cookies.json"))
    print("Cookies sauvegardés:", ROOT/"pinterest_cookies.json")
    b.close()