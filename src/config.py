import configparser
from pathlib import Path

_config = None

def carregar(caminho: str | Path | None = None) -> configparser.ConfigParser:
    global _config
    if _config is not None:
        return _config

    if caminho is None:
        # config.ini na raiz do projeto (um nível acima de src/)
        caminho = Path(__file__).resolve().parent.parent / ".ini"

    parser = configparser.ConfigParser(interpolation=None)  # None: evita erro com '%' em senhas/tokens
    if not parser.read(caminho, encoding="utf-8"):
        raise FileNotFoundError(f"config.ini não encontrado: {caminho}")

    _config = parser
    return _config


def get(secao: str, chave: str, default=None, tipo=str):
    parser = carregar()
    if not parser.has_option(secao, chave):
        if default is not None:
            return default
        raise KeyError(f"[{secao}] {chave} não existe no config.ini")
    return tipo(parser.get(secao, chave))


def get_lista(secao: str, chave: str, default=None) -> list[str]:
    parser = carregar()
    if not parser.has_option(secao, chave):
        return default or []
    bruto = parser.get(secao, chave)
    return [item.strip() for item in bruto.split(",") if item.strip()]


def recarregar():
    """Útil para testes — força reler o .ini do disco."""
    global _config
    _config = None