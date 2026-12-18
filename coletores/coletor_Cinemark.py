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

sessoesPorFilme= {}
filmes_por_dia = {}

dias = []
for item in filmes:
    filme = item["movie"]
    nome = filme["name"]
    datas = item["dates"]

    for data in datas:
        dia = data["date"].split("T")[0]
        salas = data["rooms"]

        #salva os dias pra juntas os filmes por dia
        if dia not in dias:
            dias.append(dia)

        for sala in salas:
            sessoes = sala["sessions"]
            for sessao in sessoes:
                dataDoFilme = sessao["date"].split("T")[0]
                if sessao["expired"] == False:
                    filmeNaLista = sessoesPorFilme.setdefault(nome, {})
                    filmeNaLista = {
                        "dados" : {
                            "data": ,
                            "cinema":,
                            "titulo": ,
                            "genero": ,
                            "classificacao":,
                            "sala": ,
                            "horario": ,
                            "idioma": ,
                            "formato": ,
                            "imax": ,
                            "link_ingresso": 
                        },
                        "sessoes": []

                    }
                    filmeNaLista.append(sessao)
    

filmesExistentes = []
for data in dias:
    filmes_por_dia.setdefault(data, [])
    for filme, informaçoes in sessoesPorFilme.items():  
        for informaçao in informaçoes:
            diaDoFilme = informaçao["date"].split("T")[0]
            horario = informaçao["date"].split("T")[1]
print(sessoesPorFilme)    

with open("filmes do cinemark.json", "w", encoding="utf-8") as f:
    json.dump(dados, f, ensure_ascii=False, indent=2)
