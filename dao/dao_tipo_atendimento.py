from __future__ import annotations
from typing import TYPE_CHECKING
from dao.dao_abstrato import DAOAbstrato

if TYPE_CHECKING:
    from entidade.tipo_atendimento import TipoAtendimento

class TipoAtendimentoDAO(DAOAbstrato):
    def __init__(self):
        super().__init__('tipos_atendimentos.pkl')

    def add(self, tipo_atendimento: TipoAtendimento):
        if isinstance(tipo_atendimento, TipoAtendimento):
            super().add(tipo_atendimento.codigo, tipo_atendimento)

    def get(self, key: str):
        if isinstance(key, str):
            return super().get(key)

    def remove(self, key: str):
        if isinstance(key, str):
            return super().remove(key)