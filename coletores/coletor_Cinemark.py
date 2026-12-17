import requests
import json
import requests
from bs4 import BeautifulSoup
import time

url = "https://br-www-frontend-ext-prod.cinemark.com.br/bff-api/v1/sessions/movie"
params = {"theaterId": 768}
headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Origin": "https://www.cinemark.com.br",
    "Referer": "https://www.cinemark.com.br/",
}

resp = requests.get(url, params=params, headers=headers, timeout=15)
resp.raise_for_status()
dados = resp.json()
dado = dados["dataResult"]
cinema = dado["theaterName"]

filmes = dado["movies"]

for item in filmes:
    #filme = item["movie"]
    nome = item["movie"]["name"]
    datas = item["dates"]
    for data in datas:
        dia = data["date"]
        salas = data["rooms"]
        print(dia, " | ")
        print("\n")
        for sala in salas:
            sessoes = sala["sessions"]
            for sessao in sessoes:
                expirado = sessao["expired"]
                horario = sessao["date"]
                if(expirado == False):
                    print(nome, " | ", horario)

                    



    

with open("filmes do cinemark.json", "w", encoding="utf-8") as f:
    json.dump(dados, f, ensure_ascii=False, indent=2)
