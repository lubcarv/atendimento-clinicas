from datetime import datetime

class Relatorio:
    def __init__(self, titulo: str, linhas: list[str]) -> None:
        self.__id = datetime.now().strftime('%Y%m%d%H%M%S%f')
        self.__titulo = titulo
        self.__data_geracao = datetime.now().strftime('%d/%m/%Y %H:%M')
        self.__linhas = linhas

    @property
    def id(self) -> str:
        return self.__id

    @property
    def titulo(self) -> str:
        return self.__titulo

    @property
    def data_geracao(self) -> str:
        return self.__data_geracao

    @property
    def linhas(self) -> list[str]:
        return self.__linhas
