import requests
from bs4 import BeautifulSoup
import json



def coletar_minas():
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept-Language": "pt-BR,pt;q=0.9",
    }

    url = "https://minastenisclube.com.br/cultura/cinema/"
    resp = requests.get(url, headers = headers)

    soup = BeautifulSoup(resp.text, 'html.parser')
    secaoPorDia = soup.select(".sessoes-dia")
    filmes = soup.select(".sessoes-dia .sessao-info")


    sessoes = []

    for secao in secaoPorDia:
        data  = secao.get("data-data")
        for filme in secao.select(".sessao-info"):
            nome = filme.select_one(".cinema-col-1 h4 a").get_text(strip=True)
            genero = filme.select_one(".cinema-info-inline > div").get_text(strip=True)
            classificacao = filme.select_one(".cinema-info-inline img").get("alt")
            sala = filme.select_one(".cinema-col-2 > div .salas").get_text(strip=True)
            horario = filme.select_one(".cinema-col-2 span").get_text(strip=True)

            sessao = {
                "data": data,
                "cinema": "Minas Tênis Clube",
                "filme": nome,
                "genero": genero,
                "classificacao": classificacao,
                "sala": sala,
                "horario": horario,
            }
            sessoes.append(sessao)
    return sessoes

todas = coletar_minas()
with open("filmes.json", "w", encoding="utf-8") as f:
    json.dump(todas, f, ensure_ascii=False, indent=2)


