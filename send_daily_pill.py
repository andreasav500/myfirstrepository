"""
Pillola di Cultura Giornaliera
------------------------------
Chiama l'API di Claude per generare una pillola di cultura generale
in 3 righe, ruotando tra categorie diverse, e la invia via Telegram.

Variabili d'ambiente richieste (impostale come GitHub Secrets):
- ANTHROPIC_API_KEY   -> la tua chiave API Anthropic
- TELEGRAM_BOT_TOKEN  -> il token del bot ottenuto da @BotFather
- TELEGRAM_CHAT_ID    -> il tuo chat_id personale
"""

import os
import random
import sys
from datetime import date

import requests

# ---------------------------------------------------------------------------
# CONFIGURAZIONE TEMI
# Modifica liberamente questa lista per aggiungere/togliere categorie.
# ---------------------------------------------------------------------------
TEMI = [
    "Storia antica e civiltà del passato",
    "Scienza e scoperte scientifiche",
    "Arte e storia dell'arte",
    "Letteratura e grandi autori",
    "Filosofia e pensiero",
    "Geografia e culture del mondo",
    "Tecnologia e innovazione",
    "Musica classica e storia della musica",
    "Astronomia e universo",
    "Curiosità linguistiche ed etimologia",
]


def scegli_tema() -> str:
    """Sceglie un tema. Di default ruota in base al giorno dell'anno,
    così non si ripete lo stesso tema in modo troppo ravvicinato.
    In alternativa puoi usare random.choice(TEMI) per un mix puramente casuale.
    """
    giorno_anno = date.today().timetuple().tm_yday
    return TEMI[giorno_anno % len(TEMI)]


def genera_pillola(tema: str) -> str:
    api_key = os.environ["ANTHROPIC_API_KEY"]

    prompt = (
        f"Scrivi una 'pillola di cultura generale' sul tema: {tema}. "
        "Regole: esattamente 3 righe, linguaggio chiaro e diretto, "
        "un fatto interessante e poco banale, nessuna introduzione "
        "tipo 'ecco la pillola', vai dritto al contenuto. "
        "Scrivi in italiano."
    )

    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": "claude-sonnet-4-6",
            "max_tokens": 300,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    testo = "".join(
        block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
    )
    return testo.strip()


def invia_telegram(messaggio: str) -> None:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = requests.post(
        url,
        json={"chat_id": chat_id, "text": messaggio},
        timeout=30,
    )
    response.raise_for_status()


def main() -> int:
    try:
        tema = scegli_tema()
        pillola = genera_pillola(tema)
        messaggio = f"📚 Pillola di cultura - {date.today().strftime('%d/%m/%Y')}\n\n{pillola}"
        invia_telegram(messaggio)
        print("Messaggio inviato con successo.")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"Errore durante l'invio: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
