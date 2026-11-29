from __future__ import annotations
from dao.dao_abstrato import DAOAbstrato
from entidade.atendimento import Atendimento


class AtendimentoDAO(DAOAbstrato):
    """Grava os atendimentos em atendimentos.pkl, com o código como chave.
    Procedimentos, pagamentos e acompanhante são partes do atendimento (composição),
    então o pickle grava tudo junto, dentro do próprio atendimento."""

    def __init__(self) -> None:
        super().__init__('atendimentos.pkl')

    def add(self, atendimento: Atendimento) -> None:
        if isinstance(atendimento, Atendimento):
            super().add(atendimento.codigo, atendimento)

    def get(self, key: str) -> Atendimento | None:
        if isinstance(key, str):
            return super().get(key)

    def remove(self, key: str) -> None:
        if isinstance(key, str):
            super().remove(key)
