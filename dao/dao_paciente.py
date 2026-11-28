from __future__ import annotations
from typing import TYPE_CHECKING
from dao.dao_abstrato import DAOAbstrato

if TYPE_CHECKING:
    from entidade.paciente import Paciente

class PacienteDAO(DAOAbstrato):
    def __init__(self):
        super().__init__('pacientes.pkl')

    def add(self, paciente: Paciente):
        if isinstance(paciente, Paciente):
            super().add(paciente.cpf, paciente)

    def get(self, key: str):
        if isinstance(key, str):
            return super().get(key)

    def remove(self, key: str):
        if isinstance(key, str):
            return super().remove(key)

    

    

