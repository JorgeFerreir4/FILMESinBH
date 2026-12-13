import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

#PADRAO DE DATA DO SITE, PARA MELHOR ORDENAÇÂO
data_site = "11/12/2026"
#MOSTA COMO TA A DATA, PARA RECONHECER QUANDO MUDAR ANTES DE MANDAR PRO JSON
#NA FORMATAÇÂO CORRETA:
data_obj = datetime.strptime(data_site, "%d/%m/%Y")

def coletar_minas():
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept-Language": "pt-BR,pt;q=0.9",
    }

    url = "https://minastenisclube.com.br/cultura/cinema/"
    resp = requests.get(url, headers = headers)

    soup = BeautifulSoup(resp.text, 'html.parser')
    secaoPorDia = soup.select(".sessoes-dia")
    #filmes = soup.select(".sessoes-dia .sessao-info")
    sessoes = []

    for secao in secaoPorDia:

        data  = secao.get("data-data")#DATA NO FORMATO %d/%m/%Y
        #TRASNFORMA A DATA EM UM OBJ O QUAL SABE OQ È DIA,MES e ANO
        data = datetime.strptime(data, "%d/%m/%Y")
        data2 = data.strftime("%Y-%m-%d")#DATA NO FORMATO CORRETO Y/M/D

        #TODOS OS FILME DE UM DETERMINADO DIA
        filmes = secao.select(".sessao-info")


        for filme in filmes:

            #TODOS OS HRR DE UM FIME SE TIVER MAIS DE UM
            horarios = filme.select(".cinema-col-2 .horario")

            for hora in horarios:
                horario = hora.get_text(strip=True)
                nome = filme.select_one(".cinema-col-1 h4 a").get_text(strip=True)
                genero = filme.select_one(".cinema-info-inline > div").get_text(strip=True)
                classificacao = filme.select_one(".cinema-info-inline img").get("alt")
                sala = filme.select_one(".cinema-col-2 > div .salas").get_text(strip=True)
                print(nome," | ", horario)

                sessao = {
                "data": data2,
                "cinema": "Minas Tênis Clube",
                "titulo": nome,
                "genero": genero,
                "classificacao": classificacao,
                "sala": sala,
                "horario": horario,
                "idioma": None,
                }
                sessoes.append(sessao)
        
        print("\n")
        print("\n")
    return sessoes

todas = coletar_minas()

with open("filmes.json", "w", encoding="utf-8") as f:
    json.dump(todas, f, ensure_ascii=False, indent=2)


