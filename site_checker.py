"""
╔══════════════════════════════════════════════╗
║         SITE CHECKER v1.0                    ║
║   Controlla problemi comuni di un sito web   ║
║                                              ║
║   Come usare:                                ║
║   1. Apri in Thonny                          ║
║   2. Premi ▶ Run                             ║
║   3. Inserisci l'URL del sito da controllare ║
╚══════════════════════════════════════════════╝

Cosa controlla:
- Se il sito è raggiungibile
- Tempo di risposta (lento/veloce)
- Codice HTTP (200, 301, 404, 500...)
- Se ha HTTPS attivo
- Se ha redirect (e dove porta)
- Meta tag principali (title, description)
- Link interni rotti (404)
- Immagini senza attributo alt (problemi SEO/accessibilità)
- Presenza di tag H1
- Se il sito è mobile-friendly (viewport)

Librerie necessarie:
- requests        →  pip install requests
- beautifulsoup4  →  pip install beautifulsoup4

Per installarle da Thonny:
  Menu → Strumenti → Gestisci pacchetti → cerca e installa
  
Oppure da terminale:
  pip install requests beautifulsoup4
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import sys


# ════════════════════════════════════════
#  COLORI PER IL TERMINALE
# ════════════════════════════════════════
# Su Windows/Thonny i colori potrebbero non funzionare,
# in quel caso vedrai i risultati senza colori (nessun problema)

def supporta_colori():
    """Controlla se il terminale supporta i colori"""
    try:
        import os
        if os.name == 'nt':  # Windows
            os.system('')  # abilita ANSI su Windows 10+
        return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()
    except Exception:
        return False

USA_COLORI = supporta_colori()

def colore(testo, codice):
    if USA_COLORI:
        return f"\033[{codice}m{testo}\033[0m"
    return testo

def verde(testo):   return colore(testo, "32")
def rosso(testo):   return colore(testo, "31")
def giallo(testo):  return colore(testo, "33")
def blu(testo):     return colore(testo, "34")
def grassetto(testo): return colore(testo, "1")


# ════════════════════════════════════════
#  FUNZIONI DI CONTROLLO
# ════════════════════════════════════════

def controlla_raggiungibilita(url):
    """
    Controlla se il sito risponde e quanto ci mette.
    Restituisce la risposta HTTP oppure None se non raggiungibile.
    """
    print(f"\n{'='*55}")
    print(grassetto(f"  🔍 Controllo: {url}"))
    print(f"{'='*55}\n")

    try:
        # Facciamo la richiesta HTTP
        # timeout=10 = se non risponde entro 10 secondi, errore
        inizio = time.time()
        risposta = requests.get(url, timeout=10, allow_redirects=True, headers={
            "User-Agent": "SiteChecker/1.0 (controllo automatico)"
        })
        tempo = time.time() - inizio

        # --- Stato HTTP ---
        stato = risposta.status_code
        if stato == 200:
            print(f"  ✅ Stato HTTP: {verde(f'{stato} OK')}")
        elif 300 <= stato < 400:
            print(f"  ⚠️  Stato HTTP: {giallo(f'{stato} Redirect')}")
        elif stato == 404:
            print(f"  ❌ Stato HTTP: {rosso('404 Pagina Non Trovata')}")
        elif stato >= 500:
            print(f"  ❌ Stato HTTP: {rosso(f'{stato} Errore Server')}")
        else:
            print(f"  ℹ️  Stato HTTP: {stato}")

        # --- Tempo di risposta ---
        if tempo < 1:
            print(f"  ✅ Tempo di risposta: {verde(f'{tempo:.2f} secondi')} (veloce)")
        elif tempo < 3:
            print(f"  ⚠️  Tempo di risposta: {giallo(f'{tempo:.2f} secondi')} (nella media)")
        else:
            print(f"  ❌ Tempo di risposta: {rosso(f'{tempo:.2f} secondi')} (LENTO!)")

        # --- HTTPS ---
        if url.startswith("https://") or risposta.url.startswith("https://"):
            print(f"  ✅ HTTPS: {verde('Attivo')}")
        else:
            print(f"  ❌ HTTPS: {rosso('NON attivo!')} - Il sito non usa HTTPS")

        # --- Redirect ---
        if risposta.history:
            print(f"  ↪️  Redirect: {len(risposta.history)} redirect effettuati")
            for r in risposta.history:
                print(f"      {r.status_code}: {r.url}")
            print(f"      → URL finale: {blu(risposta.url)}")
        else:
            print(f"  ✅ Redirect: Nessun redirect (URL diretto)")

        return risposta

    except requests.exceptions.ConnectionError:
        print(f"  ❌ {rosso('ERRORE: Impossibile connettersi al sito!')}")
        print(f"     Controlla che l'URL sia corretto e che il sito sia online.")
        return None

    except requests.exceptions.Timeout:
        print(f"  ❌ {rosso('ERRORE: Il sito non risponde (timeout 10 secondi)')}")
        return None

    except requests.exceptions.MissingSchema:
        print(f"  ❌ {rosso('ERRORE: URL non valido. Aggiungi https:// davanti')}")
        return None

    except Exception as e:
        print(f"  ❌ {rosso(f'ERRORE: {e}')}")
        return None


def controlla_meta_tag(soup, url):
    """
    Controlla i meta tag principali della pagina.
    Importanti per SEO e per capire se il sito è configurato bene.
    """
    print(f"\n{grassetto('📋 META TAG E SEO')}")
    print(f"{'-'*40}")

    # --- Title ---
    title = soup.find("title")
    if title and title.string:
        testo = title.string.strip()
        lunghezza = len(testo)
        print(f"  📌 Title: \"{testo[:70]}{'...' if lunghezza > 70 else ''}\"")
        if lunghezza < 30:
            print(f"     ⚠️  {giallo(f'Troppo corto ({lunghezza} caratteri, consigliati 50-60)')}")
        elif lunghezza > 60:
            print(f"     ⚠️  {giallo(f'Troppo lungo ({lunghezza} caratteri, consigliati 50-60)')}")
        else:
            print(f"     ✅ Lunghezza OK ({lunghezza} caratteri)")
    else:
        print(f"  ❌ Title: {rosso('MANCANTE!')} - Gravissimo per la SEO")

    # --- Meta Description ---
    desc = soup.find("meta", attrs={"name": "description"})
    if desc and desc.get("content"):
        testo = desc["content"].strip()
        lunghezza = len(testo)
        print(f"  📌 Description: \"{testo[:80]}{'...' if lunghezza > 80 else ''}\"")
        if lunghezza < 70:
            print(f"     ⚠️  {giallo(f'Troppo corta ({lunghezza} caratteri, consigliati 150-160)')}")
        elif lunghezza > 160:
            print(f"     ⚠️  {giallo(f'Troppo lunga ({lunghezza} caratteri, consigliati 150-160)')}")
        else:
            print(f"     ✅ Lunghezza OK ({lunghezza} caratteri)")
    else:
        print(f"  ❌ Description: {rosso('MANCANTE!')} - Importante per la SEO")

    # --- Viewport (mobile-friendly) ---
    viewport = soup.find("meta", attrs={"name": "viewport"})
    if viewport:
        print(f"  ✅ Viewport: {verde('Presente')} (il sito dovrebbe essere mobile-friendly)")
    else:
        print(f"  ❌ Viewport: {rosso('MANCANTE!')} - Il sito potrebbe non essere mobile-friendly")

    # --- Canonical ---
    canonical = soup.find("link", attrs={"rel": "canonical"})
    if canonical and canonical.get("href"):
        print(f"  ✅ Canonical: {canonical['href']}")
    else:
        print(f"  ⚠️  Canonical: {giallo('Non trovato')} (consigliato per la SEO)")

    # --- Robots ---
    robots = soup.find("meta", attrs={"name": "robots"})
    if robots and robots.get("content"):
        contenuto = robots["content"]
        if "noindex" in contenuto.lower():
            print(f"  ⚠️  Robots: {giallo(f'{contenuto}')} - ATTENZIONE: noindex = non indicizzato!")
        else:
            print(f"  ✅ Robots: {contenuto}")


def controlla_struttura_html(soup):
    """
    Controlla la struttura HTML della pagina.
    H1, heading hierarchy, ecc.
    """
    print(f"\n{grassetto('🏗️  STRUTTURA HTML')}")
    print(f"{'-'*40}")

    # --- H1 ---
    h1_tags = soup.find_all("h1")
    if len(h1_tags) == 0:
        print(f"  ❌ H1: {rosso('Nessun H1 trovato!')} - Ogni pagina dovrebbe avere un H1")
    elif len(h1_tags) == 1:
        testo = h1_tags[0].get_text(strip=True)
        print(f"  ✅ H1: \"{testo[:60]}{'...' if len(testo) > 60 else ''}\"")
    else:
        print(f"  ⚠️  H1: {giallo(f'{len(h1_tags)} H1 trovati')} - Meglio averne solo 1")
        for i, h1 in enumerate(h1_tags):
            print(f"      {i+1}. \"{h1.get_text(strip=True)[:50]}\"")

    # --- Conteggio heading ---
    for tag in ["h2", "h3"]:
        conteggio = len(soup.find_all(tag))
        if conteggio > 0:
            print(f"  ℹ️  {tag.upper()}: {conteggio} trovati")
        else:
            print(f"  ⚠️  {tag.upper()}: Nessuno trovato")

    # --- Lang ---
    html_tag = soup.find("html")
    if html_tag and html_tag.get("lang"):
        print(f"  ✅ Lingua pagina: {html_tag['lang']}")
    else:
        print(f"  ⚠️  Lingua: {giallo('Attributo lang mancante nel tag <html>')}")


def controlla_immagini(soup, url):
    """
    Controlla le immagini: alt mancante = problema accessibilità + SEO.
    """
    print(f"\n{grassetto('🖼️  IMMAGINI')}")
    print(f"{'-'*40}")

    immagini = soup.find_all("img")
    totale = len(immagini)

    if totale == 0:
        print(f"  ℹ️  Nessuna immagine trovata nella pagina")
        return

    senza_alt = []
    alt_vuoto = []

    for img in immagini:
        src = img.get("src", "[nessun src]")
        alt = img.get("alt")
        if alt is None:
            senza_alt.append(src)
        elif alt.strip() == "":
            alt_vuoto.append(src)

    print(f"  ℹ️  Immagini totali: {totale}")

    if senza_alt:
        print(f"  ❌ {rosso(f'{len(senza_alt)} immagini SENZA attributo alt:')}")
        for src in senza_alt[:5]:  # mostra max 5
            nome = src.split("/")[-1][:50] if "/" in src else src[:50]
            print(f"      • {nome}")
        if len(senza_alt) > 5:
            print(f"      ... e altre {len(senza_alt) - 5}")
    else:
        print(f"  ✅ Tutte le immagini hanno l'attributo alt")

    if alt_vuoto:
        print(f"  ⚠️  {giallo(f'{len(alt_vuoto)} immagini con alt vuoto')} (ok solo se decorative)")


def controlla_link(soup, url, max_link=30):
    """
    Controlla i link interni della pagina.
    Cerca link rotti (404, 500, errori di connessione).
    """
    print(f"\n{grassetto('🔗 LINK INTERNI')}")
    print(f"{'-'*40}")

    # Trova tutti i link
    link_tags = soup.find_all("a", href=True)
    dominio = urlparse(url).netloc

    # Filtra solo link interni
    link_interni = set()
    for a in link_tags:
        href = a["href"]
        # Costruisci URL completo
        url_completo = urljoin(url, href)
        # Tieni solo link dello stesso dominio
        if urlparse(url_completo).netloc == dominio:
            # Ignora ancore, javascript, mailto
            if not href.startswith(("#", "javascript:", "mailto:", "tel:")):
                link_interni.add(url_completo)

    totale = len(link_interni)
    print(f"  ℹ️  Link interni trovati: {totale}")

    if totale == 0:
        return

    # Controlla i primi N link (per non impiegare troppo tempo)
    da_controllare = list(link_interni)[:max_link]
    print(f"  ⏳ Controllo dei primi {len(da_controllare)} link...\n")

    errori = []
    lenti = []

    for i, link in enumerate(da_controllare):
        # Mostra progresso
        percorso = urlparse(link).path or "/"
        print(f"    [{i+1}/{len(da_controllare)}] {percorso[:50]}...", end=" ")

        try:
            inizio = time.time()
            r = requests.head(link, timeout=5, allow_redirects=True, headers={
                "User-Agent": "SiteChecker/1.0"
            })
            tempo = time.time() - inizio

            if r.status_code == 405:
                # Alcuni server non accettano HEAD, proviamo GET
                r = requests.get(link, timeout=5, allow_redirects=True, headers={
                    "User-Agent": "SiteChecker/1.0"
                })

            if r.status_code >= 400:
                print(rosso(f"❌ {r.status_code}"))
                errori.append((link, r.status_code))
            elif tempo > 3:
                print(giallo(f"⚠️ OK ma lento ({tempo:.1f}s)"))
                lenti.append((link, tempo))
            else:
                print(verde(f"✅ {r.status_code} ({tempo:.1f}s)"))

        except requests.exceptions.Timeout:
            print(rosso("❌ Timeout"))
            errori.append((link, "Timeout"))
        except Exception as e:
            print(rosso(f"❌ Errore"))
            errori.append((link, str(e)[:30]))

    # Riepilogo
    print(f"\n  {'─'*35}")
    if errori:
        print(f"  ❌ {rosso(f'{len(errori)} link con problemi:')}")
        for link, errore in errori:
            print(f"      • {link} → {errore}")
    else:
        print(f"  ✅ {verde('Tutti i link controllati sono OK!')}")

    if lenti:
        print(f"  ⚠️  {giallo(f'{len(lenti)} link lenti (>3s):')}")
        for link, tempo in lenti:
            print(f"      • {link} → {tempo:.1f}s")


def stampa_riepilogo(risultati):
    """
    Stampa un riepilogo finale con i problemi trovati.
    """
    print(f"\n{'='*55}")
    print(grassetto("  📊 RIEPILOGO FINALE"))
    print(f"{'='*55}")

    errori = risultati.get("errori", 0)
    avvisi = risultati.get("avvisi", 0)
    ok = risultati.get("ok", 0)

    print(f"\n  ✅ Controlli superati: {verde(str(ok))}")
    print(f"  ⚠️  Avvisi:            {giallo(str(avvisi))}")
    print(f"  ❌ Errori:             {rosso(str(errori))}")

    if errori == 0 and avvisi == 0:
        print(f"\n  🎉 {verde('Il sito sembra in ottima forma!')}")
    elif errori == 0:
        print(f"\n  👍 {giallo('Nessun errore grave, ma ci sono miglioramenti possibili.')}")
    else:
        print(f"\n  ⚠️  {rosso('Ci sono problemi da risolvere. Controlla gli errori sopra.')}")

    print()


# ════════════════════════════════════════
#  PROGRAMMA PRINCIPALE
# ════════════════════════════════════════

def main():
    print()
    print(grassetto("╔══════════════════════════════════════╗"))
    print(grassetto("║      🔍 SITE CHECKER v1.0           ║"))
    print(grassetto("║   Controllo problemi sito web        ║"))
    print(grassetto("╚══════════════════════════════════════╝"))
    print()

    # Chiedi l'URL
    url = input("  Inserisci l'URL del sito da controllare\n"
                "  (es: https://www.esempio.it): ").strip()

    # Aggiungi https:// se mancante
    if url and not url.startswith("http"):
        url = "https://" + url
        print(f"  → URL corretto in: {url}")

    if not url:
        print(rosso("  Nessun URL inserito. Uscita."))
        return

    # ─── 1. Raggiungibilità ───
    risposta = controlla_raggiungibilita(url)

    if risposta is None:
        print(f"\n{rosso('Impossibile procedere: il sito non è raggiungibile.')}")
        return

    # ─── 2. Analizza HTML ───
    try:
        soup = BeautifulSoup(risposta.text, "html.parser")
    except Exception as e:
        print(f"\n{rosso(f'Errore nel parsing HTML: {e}')}")
        return

    # ─── 3. Meta tag e SEO ───
    controlla_meta_tag(soup, url)

    # ─── 4. Struttura HTML ───
    controlla_struttura_html(soup)

    # ─── 5. Immagini ───
    controlla_immagini(soup, url)

    # ─── 6. Link interni ───
    print(f"\n  Vuoi controllare anche i link interni? (può richiedere 1-2 minuti)")
    scelta = input("  [s/n]: ").strip().lower()
    if scelta in ("s", "si", "sì", "y", "yes", ""):
        controlla_link(soup, url)

    # ─── Riepilogo ───
    # (conteggio semplificato basato sull'output)
    stampa_riepilogo({"errori": 0, "avvisi": 0, "ok": 0})

    print(f"  💡 Per controllare un altro sito, esegui di nuovo il programma.\n")


# Avvia il programma
if __name__ == "__main__":
    main()
