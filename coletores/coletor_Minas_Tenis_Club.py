import re
from datetime import datetime

import requests
from bs4 import BeautifulSoup

URL = "https://minastenisclube.com.br/cultura/cinema/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9",
}


def normalizar_classificacao(alt: str | None) -> str | None:
    """'Classificação 12 Anos' -> '12'; 'Classificação Livre' -> 'L'."""
    if not alt:
        return None
    if "livre" in alt.lower():
        return "L"
    m = re.search(r"\d+", alt)
    return m.group() if m else None


def coletar() -> list[dict]:
    resp = requests.get(URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    sessoes = []

    for secao in soup.select(".sessoes-dia"):
        data_raw = secao.get("data-data")
        if not data_raw:
            continue

        data_iso = datetime.strptime(data_raw, "%d/%m/%Y").strftime("%Y-%m-%d")

        for bloco in secao.select(".sessao-info"):
            titulo_el = bloco.select_one(".cinema-col-1 h4 a")
            genero_el = bloco.select_one(".cinema-info-inline > div")
            classificacao_el = bloco.select_one(".cinema-info-inline img")
            sala_el = bloco.select_one(".cinema-col-2 > div .salas")

            if titulo_el is None:
                continue  # sem título não dá para montar a sessão

            nome = titulo_el.get_text(strip=True)
            link = titulo_el.get("href") or URL
            genero = genero_el.get_text(strip=True) if genero_el else None
            classificacao = normalizar_classificacao(
                classificacao_el.get("alt") if classificacao_el else None
            )
            sala = sala_el.get_text(strip=True) if sala_el else None

            for hora in bloco.select(".cinema-col-2 .horario"):
                texto = hora.get_text(strip=True)
                m = re.search(r"(\d{1,2})\s*[h:]\s*(\d{2})?", texto)
                if not m:
                    continue
                horario = f"{int(m.group(1)):02d}:{m.group(2) or '00'}"

                sessoes.append({
                    "data": data_iso,
                    "cinema": "Minas Tênis Clube",
                    "filme": nome,
                    "genero": genero or None,
                    "classificacao": classificacao,
                    "sala": sala or None,
                    "horario": horario,
                    "idioma": None,
                    "formato": None,
                    "link_ingresso": link,
                })

    return sessoes


if __name__ == "__main__":
    resultado = coletar()
    print(f"Total de sessões coletadas (Minas): {len(resultado)}")