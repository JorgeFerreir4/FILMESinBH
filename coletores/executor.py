import json
import re
from datetime import date, datetime
from pathlib import Path

from coletor_Cineart import coletar as coletar_cineart
from coletor_Cinemark import coletar as coletar_cinemark
from coletor_Minas_Tenis_Club import coletar as coletar_minas

ARQUIVO_SAIDA = Path(__file__).resolve().parent / "filmes.json"

COLETORES = [
    ("cineart", coletar_cineart),
    ("cinemark", coletar_cinemark),
    ("minas", coletar_minas),
]

# Campos que TODA sessão precisa ter (na mesma ordem em todo o JSON)
CAMPOS = [
    "data",
    "cinema",
    "filme",
    "genero",
    "classificacao",
    "sala",
    "horario",
    "idioma",
    "formato",
    "link_ingresso",
]

# Campos sem os quais a sessão não faz sentido
OBRIGATORIOS = ["data", "cinema", "filme", "horario"]

REGEX_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REGEX_HORA = re.compile(r"^\d{2}:\d{2}$")


def padronizar(sessao: dict) -> dict | None:
    """Garante todos os campos; devolve None se a sessão for inválida."""
    s = {campo: sessao.get(campo) for campo in CAMPOS}

    # texto vazio vira None
    for campo, valor in s.items():
        if isinstance(valor, str):
            s[campo] = valor.strip() or None

    if any(s[c] is None for c in OBRIGATORIOS):
        return None
    if not REGEX_DATA.match(s["data"]) or not REGEX_HORA.match(s["horario"]):
        return None

    return s


def main() -> None:
    sessoes = []

    for nome, coletar in COLETORES:
        try:
            resultado = coletar()
            sessoes.extend(resultado)
            print(f"[OK] {nome}: {len(resultado)} sessão(ões)")
        except Exception as erro:
            print(f"[ERRO] {nome}: {erro}")

    # padroniza e descarta sessões inválidas
    total_bruto = len(sessoes)
    sessoes = [p for p in (padronizar(s) for s in sessoes) if p is not None]
    descartadas = total_bruto - len(sessoes)
    if descartadas:
        print(f"[AVISO] {descartadas} sessão(ões) inválida(s) descartada(s)")

    # só hoje em diante
    hoje = date.today().isoformat()
    sessoes = [s for s in sessoes if s["data"] >= hoje]

    sessoes.sort(key=lambda s: (s["data"], s["cinema"], s["filme"], s["horario"]))

    if not sessoes:
        print("Nenhuma sessão coletada, mantendo o arquivo antigo.")
        return

    payload = {
        "atualizado_em": datetime.now().astimezone().isoformat(),
        "total": len(sessoes),
        "sessoes": sessoes,
    }

    # gravação segura: escreve num temporário e troca no final
    tmp = ARQUIVO_SAIDA.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(ARQUIVO_SAIDA)
    print(f"Salvo em {ARQUIVO_SAIDA} ({len(sessoes)} sessões).")


if __name__ == "__main__":
    main()