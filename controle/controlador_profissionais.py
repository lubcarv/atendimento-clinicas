from __future__ import annotations
from typing import TYPE_CHECKING
from limite.tela_profissional import TelaProfissional
from entidade.profissional import Profissional
from exceptions.profissional_repetido_exception import ProfissionalRepetidoException
from exceptions.profissional_inexistente_exception import ProfissionalInexistenteException
from dao.dao_profissional import ProfissionalDAO

if TYPE_CHECKING:
    from controle.controlador_sistema import ControladorSistema

class ControladorProfissionais:
    def __init__(self, controlador_sistema: ControladorSistema) -> None:
        self.__controlador_sistema = controlador_sistema
        self.__tela_profissional = TelaProfissional()
        self.__profissional_dao = ProfissionalDAO()

    def pega_profissional_por_cpf(self, cpf: str) -> Profissional | None:
        return self.__profissional_dao.get(cpf)

    def __dados_do_profissional(self, profissional: Profissional) -> dict:
        return {'nome': profissional.nome,
                'celular': profissional.celular,
                'cpf': profissional.cpf,
                'data_nascimento': profissional.data_nascimento.strftime('%d/%m/%Y'),
                'especialidade': profissional.especialidade,
                'registro_profissional': profissional.registro_profissional}

    def __seleciona_profissional(self) -> Profissional | None:
        profissionais = list(self.__profissional_dao.get_all())
        if not profissionais:
            self.__tela_profissional.mostra_mensagem('Nenhum profissional cadastrado.')
            return

        lista = [self.__dados_do_profissional(p) for p in profissionais]
        cpf = self.__tela_profissional.seleciona_profissional(lista)
        if cpf is None:
            return

        try:
            profissional = self.pega_profissional_por_cpf(cpf)
            if profissional is None:
                raise ProfissionalInexistenteException(cpf)
            return profissional
        except ProfissionalInexistenteException as e:
            self.__tela_profissional.mostra_mensagem(e)
            return 

    def incluir_profissional(self) -> None:
        dados_profissional = self.__tela_profissional.pega_dados_profissional()
        if dados_profissional is None:
            return
        try:
            if self.pega_profissional_por_cpf(dados_profissional['cpf']) is not None:
                raise ProfissionalRepetidoException(dados_profissional['cpf'])
            profissional = Profissional(dados_profissional['nome'], dados_profissional['celular'], dados_profissional['cpf'], dados_profissional['data_nascimento'], dados_profissional['especialidade'], dados_profissional['registro_profissional'])
            self.__profissional_dao.add(profissional)
            self.__tela_profissional.mostra_mensagem('Profissional incluído com sucesso!')
        except ProfissionalRepetidoException as e:
            self.__tela_profissional.mostra_mensagem(e)

    def alterar_profissional(self) -> None:
        profissional = self.__seleciona_profissional()
        if profissional is None:
            return
   
        cpf_antigo = profissional.cpf
        dados = self.__tela_profissional.pega_dados_profissional(self.__dados_do_profissional(profissional))
        if dados is None:
            return

        novo_cpf = dados['cpf']
        try:
            if novo_cpf != cpf_antigo and self.pega_profissional_por_cpf(novo_cpf) is not None:
                raise ProfissionalRepetidoException(novo_cpf)

            profissional.nome = dados['nome']
            profissional.celular = dados['celular']
            profissional.cpf = dados['cpf']
            profissional.data_nascimento = dados['data_nascimento']
            profissional.especialidade = dados['especialidade']
            profissional.registro_profissional = dados['registro_profissional']
            
            if novo_cpf != cpf_antigo:
                self.__profissional_dao.remove(cpf_antigo)

            self.__profissional_dao.add(profissional)
            self.__tela_profissional.mostra_mensagem('Profissional alterado com sucesso!')
        except ProfissionalRepetidoException as e:
            self.__tela_profissional.mostra_mensagem(e)

    def lista_profissionais(self) -> None:
        profissionais = list(self.__profissional_dao.get_all())
        if not profissionais:
            self.__tela_profissional.mostra_mensagem('Nenhum profissional cadastrado')
            return
        
        self.__tela_profissional.mostra_profissional(self.__dados_do_profissional(p) for p in profissionais)

    def excluir_profissional(self) -> None:
        profissional = self.__seleciona_profissional()
        if profissional is None:
            return

        if self.__tela_profissional.confirma(f'Excluir o/a profissional {profissional.nome} com CPF {profissional.cpf}?\n'
                                             f'Ele/a também será desvinculado/a das clínicas.'):
            self.__controlador_sistema.controlador_clinica().desvincular_profissional_de_todas(profissional.cpf)
            self.__profissional_dao.remove(profissional.cpf)
            self.__tela_profissional.mostra_mensagem('Profissional removido com sucesso!')

    def pega_profissionais(self) -> list:
        return list(self.__profissional_dao.get_all())

    def retornar(self) -> None:
        self.__controlador_sistema.abre_tela()

    def abre_tela(self) -> None:
        lista_opcoes = {1: self.incluir_profissional, 2: self.alterar_profissional, 3: self.lista_profissionais, 4: self.excluir_profissional, 0: self.retornar}

        continua = True
        while continua:
            lista_opcoes[self.__tela_profissional.tela_opcoes()]()