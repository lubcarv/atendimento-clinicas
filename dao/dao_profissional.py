from __future__ import annotations
from typing import TYPE_CHECKING
from dao.dao_abstrato import DAOAbstrato

if TYPE_CHECKING:
    from entidade.profissional import Profissional

class ProfissionalDAO(DAOAbstrato):
    def __init__(self):
        super().__init__('profissionais.pkl')

    def add(self, profissional: Profissional):
        if isinstance(profissional, Profissional):
            super().add(profissional.cpf, profissional)

    def get(self, key: str):
        if isinstance(key, str):
            return super().get(key)

    def remove(self, key: str) -> None:
        if isinstance(key, str):
            return super().remove(key)