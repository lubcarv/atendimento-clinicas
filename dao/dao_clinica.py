from __future__ import annotations
from typing import TYPE_CHECKING
from dao.dao_abstrato import DAOAbstrato

if TYPE_CHECKING:
    from entidade.clinica import Clinica

class ClinicaDAO(DAOAbstrato):
    def __init__(self):
        super().__init__('clinicas.pkl')

    def add(self, clinica: Clinica):
        if isinstance(clinica, Clinica):
            super().add(clinica.codigo, clinica)

    def get(self, key: str):
        if isinstance(key, str):
            return super().get(key)

    def remove(self, key: str):
        if isinstance(key, str):
            return super().remove(key)
