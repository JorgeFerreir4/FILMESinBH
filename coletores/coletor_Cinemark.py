import time

import requests

URL = "https://br-www-frontend-ext-prod.cinemark.com.br/bff-api/v1/sessions/movie"
THEATER_IDS = [768, 767,2111,697]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Origin": "https://www.cinemark.com.br",
    "Referer": "https://www.cinemark.com.br/",
}

# 10 (áudio original) e códigos desconhecidos viram None
AUDIO_MAP = {
    20: "Dublado",
    30: "Legendado",
}

# tecnologias especiais
TECNOLOGIAS = {
    1: "D-BOX",
    2: "XD",
    10: "Infinity Vision",
}


def normalizar_classificacao(age) -> str | None:
    """'12' / '12 anos' -> '12'; 'Livre'/'L'/'0' -> 'L'."""
    if age is None:
        return None
    texto = str(age).strip().lower()
    if not texto:
        return None
    if "livre" in texto or texto in ("l", "0"):
        return "L"
    digitos = "".join(c for c in texto if c.isdigit())
    return digitos or None


def montar_formato(features: list[int]) -> str | None:
    """Todas as tecnologias + dimensão. Ex.: 'Infinity Vision · XD · 2D'."""
    tecnologias = [TECNOLOGIAS[c] for c in features if c in TECNOLOGIAS]

    dimensao = None
    if 6 in features:
        dimensao = "3D"
    elif 7 in features:
        dimensao = "2D"

    partes = tecnologias + ([dimensao] if dimensao else [])
    return " · ".join(partes) if partes else None


def _coletar_theater(theater_id: int) -> list[dict]:
    resp = requests.get(
        URL,
        params={"theaterId": theater_id},
        headers=HEADERS,
        timeout=15,
    )
    resp.raise_for_status()

    dado = resp.json()["dataResult"]
    cinema = dado.get("theaterName")
    sessoes = []

    for item in dado.get("movies", []):
        filme = item.get("movie", {})
        nome = filme.get("name")
        if not nome:
            continue
        genero = filme.get("genre") or None
        classificacao = normalizar_classificacao(filme.get("ageIndication"))

        for dia in item.get("dates", []):
            for sala in dia.get("rooms", []):
                numero_sala = sala.get("number")
                nome_sala = f"Sala {numero_sala}" if numero_sala is not None else None
                idioma = AUDIO_MAP.get(sala.get("audio"))
                formato = montar_formato(sala.get("features") or [])

                for sessao in sala.get("sessions", []):
                    if sessao.get("expired"):
                        continue

                    data_sessao, hora = sessao["date"].split("T")

                    sessoes.append({
                        "data": data_sessao,
                        "cinema": cinema,
                        "filme": nome,
                        "genero": genero,
                        "classificacao": classificacao,
                        "sala": nome_sala,
                        "horario": hora[:5],
                        "idioma": idioma,
                        "formato": formato,
                        "link_ingresso": None,
                    })

    return sessoes


def coletar(theater_ids: list[int] | None = None) -> list[dict]:
    ids = THEATER_IDS if theater_ids is None else theater_ids
    sessoes = []

    for theater_id in ids:
        try:
            sessoes.extend(_coletar_theater(theater_id))
        except Exception as e:
            print(f"Falhou: theaterId={theater_id} {e}")
        time.sleep(1)

    return sessoes


if __name__ == "__main__":
    resultado = coletar()
    print(f"Total de sessões coletadas (Cinemark): {len(resultado)}")