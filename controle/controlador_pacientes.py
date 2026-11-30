from __future__ import annotations
from typing import TYPE_CHECKING
from limite.tela_paciente import TelaPaciente
from entidade.paciente import Paciente
from exceptions.paciente_repetido_exception import PacienteRepetidoException
from exceptions.paciente_inexistente_exception import PacienteInexistenteException
from dao.dao_paciente import PacienteDAO

if TYPE_CHECKING:
    from controle.controlador_sistema import ControladorSistema

class ControladorPacientes:
    def __init__(self, controlador_sistema: ControladorSistema) -> None:
        self.__controlador_sistema = controlador_sistema
        self.__tela_paciente = TelaPaciente()
        self.__paciente_dao = PacienteDAO

    def pega_paciente_por_cpf(self, cpf: str) -> Paciente | None:
        self.__paciente_dao.get(cpf)

    def pega_pacientes(self) -> list:
        return list(self.__paciente_dao.get_all())

    def incluir_paciente(self) -> None:
        dados_paciente = self.__tela_paciente.pega_dados_paciente()
        cpf = dados_paciente['cpf']
        paciente = self.pega_paciente_por_cpf(cpf)
        try:
            if paciente == None:
                paciente = Paciente(dados_paciente['nome'], dados_paciente['celular'], dados_paciente['cpf'], dados_paciente['data_nascimento'])
                self.__paciente_dao.add(paciente)
                self.__tela_paciente.mostra_mensagem("Paciente incluído com sucesso!")

            else:
                raise PacienteRepetidoException(cpf)
        except PacienteRepetidoException as e:
            self.__tela_paciente.mostra_mensagem(e)

    def alterar_paciente(self) -> None:
        self.lista_pacientes()
        cpf_paciente = self.__tela_paciente.seleciona_paciente()
        paciente = self.pega_paciente_por_cpf(cpf_paciente)

        try:
            if paciente is not None:
                novos_dados_paciente = self.__tela_paciente.pega_dados_paciente()
                novo_cpf = novos_dados_paciente['cpf']

                if novo_cpf != cpf_paciente and self.pega_paciente_por_cpf(novo_cpf) is not None:
                    raise ValueError(f'Já existe um paciente com o código {novo_cpf}')

                paciente.nome = novos_dados_paciente['nome']
                paciente.celular = novos_dados_paciente['celular']
                paciente.cpf = novos_dados_paciente['cpf']
                paciente.data_nascimento = novos_dados_paciente['data_nascimento']

                if novo_cpf != cpf_paciente:
                    self.__paciente_dao.remove(cpf_paciente)

                self.__paciente_dao.add(paciente)
                self.__tela_paciente.mostra_mensagem("Paciente alterado com sucesso!")
            else:
                raise PacienteInexistenteException(cpf_paciente)

        except (PacienteInexistenteException, ValueError) as e:
            self.__tela_paciente.mostra_mensagem(e)

    def lista_pacientes(self) -> None:
        pacientes = self.__paciente_dao.get_all()
        if not pacientes:
            self.__tela_paciente('Nenhum paciente cadastrado')
            return
        for paciente in pacientes:
            self.__tela_paciente.mostra_paciente({'nome': paciente.nome, 'celular': paciente.celular, 
                                                'cpf': paciente.cpf, 'data_nascimento': paciente.data_nascimento})

    def excluir_paciente(self) -> None:
        self.lista_pacientes()
        cpf_paciente = self.__tela_paciente.seleciona_paciente()
        paciente = self.pega_paciente_por_cpf(cpf_paciente)

        try:
            if paciente is not None:
                self.__paciente_dao.remove(cpf_paciente)
                self.__tela_paciente.mostra_mensagem('Paciente removido com sucesso!')
                self.lista_pacientes()

            else:
                raise PacienteInexistenteException(cpf_paciente)

        except PacienteInexistenteException as e:
            self.__tela_paciente.mostra_mensagem(e)

    def retornar(self) -> None:
        self.__controlador_sistema.abre_tela()

    def abre_tela(self) -> None:
        lista_opcoes = {1: self.incluir_paciente, 2: self.alterar_paciente, 3: self.lista_pacientes, 4: self.excluir_paciente, 0: self.retornar}

        continua = True
        while continua:
            lista_opcoes[self.__tela_paciente.tela_opcoes()]()

    