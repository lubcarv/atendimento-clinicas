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
        self.__paciente_dao = PacienteDAO()

    def pega_paciente_por_cpf(self, cpf: str) -> Paciente | None:
        return self.__paciente_dao.get(cpf)

    def __dados_do_paciente(self, paciente: Paciente) -> dict:
        return {'nome': paciente.nome,
                'celular': paciente.celular,
                'cpf': paciente.cpf,
                'data_nascimento': paciente.data_nascimento.strftime('%d/%m/%Y')}

    def __seleciona_paciente(self) -> Paciente | None:
        pacientes = list(self.__paciente_dao.get_all())
        if not pacientes:
            self.__tela_paciente.mostra_mensagem('Nenhum paciente cadastrado.')
            return None

        lista = [self.__dados_do_paciente(p) for p in pacientes]
        cpf = self.__tela_paciente.seleciona_paciente(lista)
        if cpf is None:
            return None

        try:
            paciente = self.pega_paciente_por_cpf(cpf)
            if paciente is None:
                raise PacienteInexistenteException(cpf)
            return paciente
        except PacienteInexistenteException as e:
            self.__tela_paciente.mostra_mensagem(e)
            return None

    def pega_pacientes(self) -> list:
        return list(self.__paciente_dao.get_all())

    def incluir_paciente(self) -> None:
        dados_paciente = self.__tela_paciente.pega_dados_paciente()
        if dados_paciente is None:
            return

        try:
            if self.pega_paciente_por_cpf(dados_paciente['cpf']) is not None:
                raise PacienteRepetidoException(dados_paciente['cpf'])
            paciente = Paciente(dados_paciente['nome'], dados_paciente['celular'], dados_paciente['cpf'], dados_paciente['data_nascimento'])
            self.__paciente_dao.add(paciente)
            self.__tela_paciente.mostra_mensagem('Paciente incluído com sucesso!')
        except PacienteRepetidoException as e:
            self.__tela_paciente.mostra_mensagem(e)

    def alterar_paciente(self) -> None:
        paciente = self.__seleciona_paciente()
        if paciente is None:
            return

        cpf_antigo = paciente.cpf
        dados = self.__tela_paciente.pega_dados_paciente(self.__dados_do_paciente(paciente))
        if dados is None:
            return

        novo_cpf = dados['cpf']
        try:
            if novo_cpf != cpf_antigo and self.pega_paciente_por_cpf(novo_cpf) is not None:
                raise PacienteRepetidoException(novo_cpf)

            paciente.nome = dados['nome']
            paciente.celular = dados['celular']
            paciente.cpf = dados['cpf']
            paciente.data_nascimento = dados['data_nascimento']

            if novo_cpf != cpf_antigo:
                self.__paciente_dao.remove(cpf_antigo)

            self.__paciente_dao.add(paciente)
            self.__tela_paciente.mostra_mensagem("Paciente alterado com sucesso!")
        except PacienteRepetidoException as e:
            self.__tela_paciente.mostra_mensagem(e)

    def lista_pacientes(self) -> None:
        pacientes = list(self.__paciente_dao.get_all())
        if not pacientes:
            self.__tela_paciente.mostra_mensagem('Nenhum paciente cadastrado')
            return

        self.__tela_paciente.mostra_pacientes(self.__dados_do_paciente(p) for p in pacientes)

    def excluir_paciente(self) -> None:
        paciente = self.__seleciona_paciente()
        if paciente is None:
            return

        if self.__tela_paciente.confirma(f'Excluir o/a paciente {paciente.nome} com CPF {paciente.cpf}?'):
            self.__paciente_dao.remove(paciente.cpf)
            self.__tela_paciente.mostra_mensagem('Paciente removido com sucesso!')

    def retornar(self) -> None:
        self.__controlador_sistema.abre_tela()

    def abre_tela(self) -> None:
        lista_opcoes = {1: self.incluir_paciente, 2: self.alterar_paciente, 3: self.lista_pacientes, 4: self.excluir_paciente, 0: self.retornar}

        continua = True
        while continua:
            lista_opcoes[self.__tela_paciente.tela_opcoes()]()

    