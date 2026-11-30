from dao.dao_abstrato import DAOAbstrato
from entidade.relatorio import Relatorio

class RelatorioDAO(DAOAbstrato):
    def __init__(self) -> None:
        super().__init__('relatorio.pkl')

    def add(self, relatorio: Relatorio) -> None:
        if isinstance(relatorio, Relatorio):
            super().add(relatorio.tipo, relatorio)

    def get(self, key: str) -> Relatorio | None:
        if isinstance(key, str):
            return super().get(key)
        return None

    def remove(self, key: str) -> None:
        if isinstance(key, str):
            super().remove(key)
        