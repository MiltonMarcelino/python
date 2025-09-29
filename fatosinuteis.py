"""
Programa: Fatos Inúteis (com tradução e fallback local)
- Menu: "ver um fato novo" e "sair"
- Consulta a https://uselessfacts.jsph.pl/api/v2/facts/random
- Traduz automaticamente para português com deep-translator
- Se API falhar, usa um arquivo local JSON com fato padrão
"""

import json
import os

API_URL = "https://uselessfacts.jsph.pl/api/v2/facts/random"
FALLBACK_PATH = "fallback_fact.json"

# HTTP client (requests -> urllib)
try:
    import requests
    _HAS_REQUESTS = True
except Exception:
    import urllib.request
    _HAS_REQUESTS = False

# Tradutor (deep-translator)
try:
    from deep_translator import GoogleTranslator
    _HAS_TRANSLATOR = True
except Exception:
    _HAS_TRANSLATOR = False


# Funções de dados

def buscar_fato(timeout=8) -> dict:

    """Faz a requisição à API e retorna JSON. Lança exceções se falhar."""
    if _HAS_REQUESTS:
        r = requests.get(API_URL, timeout=timeout)
        r.raise_for_status()
        data = r.json()
    else:
        with urllib.request.urlopen(API_URL, timeout=timeout) as resp:  # type: ignore
            raw = resp.read().decode("utf-8")
        data = json.loads(raw)

    if not isinstance(data, dict) or "text" not in data:
        raise ValueError("Formato inesperado da API.")
    return data


def traduzir_para_pt(texto_en: str) -> str:
    """Tenta traduzir para PT-BR. Se não der, devolve original em inglês."""
    if not _HAS_TRANSLATOR:
        return texto_en
    try:
        return GoogleTranslator(source="en", target="pt").translate(texto_en)
    except Exception:
        return texto_en
    

def carregar_fallback() -> dict:
    """Carrega fato do arquivo local. Se não existir, cria um padrão."""
    if not os.path.exists(FALLBACK_PATH):
        exemplo = {
            "id": "local-0001",
            "text": "As borboletas sentem o gosto com os pés. (fallback local)",
            "source": "arquivo local",
            "language": "pt",
            "permalink": "https://example.local/fatos/local-0001"
        }
        with open(FALLBACK_PATH, "w", encoding="utf-8") as f:
            json.dump(exemplo, f, ensure_ascii=False, indent=2)
    with open(FALLBACK_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
    

def obter_fato() -> dict:

    """Tenta buscar da API; se falhar, usa fallback local."""
    try:
        return buscar_fato()
    except Exception as e:
        print(f"[!] Erro ao acessar API ({e}). Usando fallback local...")
        return carregar_fallback()
    

def formatar_fato(fato: dict) -> str:
    """Formata para exibição, traduzindo se necessário."""
    texto = fato.get("text", "")
    if fato.get("language") == "en":  # só traduz se vier em inglês
        texto = traduzir_para_pt(texto)
    return f"\n💡 Fato inútil:\n{texto}\n— fonte: {fato.get('source','desconhecida')}\n"


# Funções de interface

def mostrar_menu() -> None:
    print("\n=== Fatos Inúteis ===")
    print("1) Ver um fato novo")
    print("2) Sair")


def ler_opcao() -> str:
    try:
        return input("Escolha: ").strip()
    except EOFError:
        return "2"


def tratar_opcao(opcao: str) -> bool:
    if opcao == "1":
        fato = obter_fato()
        print(formatar_fato(fato))
        return True
    elif opcao == "2":
        print("Tchau! 👋")
        return False
    else:
        print("Opção inválida. Tente novamente.")
        return True


def main():
    while True:
        mostrar_menu()
        if not tratar_opcao(ler_opcao()):
            break


if __name__ == "__main__":
    main()
