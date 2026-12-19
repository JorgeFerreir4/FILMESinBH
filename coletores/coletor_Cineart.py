import json
import time

import requests
from bs4 import BeautifulSoup

URLS = [
    "https://www.cineart.com.br/cinema/cineart-del-rey",
    "https://www.cineart.com.br/cinema/cineart-boulevard",
    "https://www.cineart.com.br/cinema/cineart-cidade",
    "https://www.cineart.com.br/cinema/cineart-minas",
    "https://www.cineart.com.br/cinema/cineart-open-air",
    "https://www.cineart.com.br/cinema/cineart-ponteio",
    "https://www.cineart.com.br/cinema/cineart-via",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9",
}


def normalizar_idioma(legenda: str | None) -> str | None:
    """Devolve 'Dublado', 'Legendado' ou None."""
    if not legenda:
        return None
    texto = legenda.lower()
    if "dub" in texto:
        return "Dublado"
    if "leg" in texto:
        return "Legendado"
    return None


def normalizar_classificacao(age) -> str | None:
    """'12' -> '12'; 'Livre'/'L'/'0' -> 'L'."""
    if age is None:
        return None
    texto = str(age).strip().lower()
    if not texto:
        return None
    if "livre" in texto or texto in ("l", "0"):
        return "L"
    digitos = "".join(c for c in texto if c.isdigit())
    return digitos or None


def montar_formato(tipo: str | None, imax: bool) -> str | None:
    """'IMAX 3D', 'IMAX', '3D', '2D' ou None."""
    tipo = tipo.upper() if tipo else None
    if imax and tipo == "3D":
        return "IMAX 3D"
    if imax:
        return "IMAX"
    return tipo or None


def coletar_url(url: str) -> list[dict]:
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    tag = soup.select_one("cinema-prog")
    if tag is None:
        raise ValueError("Tag <cinema-prog> não encontrada")

    texto = tag.get(":cinemas")
    if not texto:
        raise ValueError("Atributo :cinemas vazio")

    dados = json.loads(texto)
    sessoes = []

    for data, dia in dados.items():
        cinema = dia.get("CINEMA")
        for filme in dia.get("FILMES", {}).values():
            nome = filme.get("TITLE")
            if not nome:
                continue
            genero = filme.get("GENRES") or None
            classificacao = normalizar_classificacao(filme.get("AGE"))

            for sala in filme.get("SALAS", {}).values():
                nome_sala = sala.get("SALA") or None
                idioma = normalizar_idioma(sala.get("LEGENDA"))

                for h in sala.get("HORARIOS", []):
                    horario = (h.get("HORARIO") or "")[:5]
                    if not horario:
                        continue

                    sessoes.append({
                        "data": data,
                        "cinema": cinema,
                        "filme": nome,
                        "genero": genero,
                        "classificacao": classificacao,
                        "sala": nome_sala,
                        "horario": horario,
                        "idioma": idioma,
                        "formato": montar_formato(sala.get("TIPO"), h.get("IMAX") == 1),
                        "link_ingresso": h.get("URL_COMPRA") or None,
                    })

    return sessoes


def coletar() -> list[dict]:
    sessoes = []

    for url in URLS:
        try:
            sessoes.extend(coletar_url(url))
        except Exception as e:
            print(f"Falhou: {url} -> {e}")
        time.sleep(1)

    return sessoes


if __name__ == "__main__":
    resultado = coletar()
    print(f"Total de sessões coletadas (Cineart): {len(resultado)}")