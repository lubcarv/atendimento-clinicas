from __future__ import annotations
from typing import TYPE_CHECKING
from limite.tela_tipo_atendimento import TelaTipoAtendimento
from entidade.tipo_atendimento import TipoAtendimento
from exceptions.tipo_atendimento_repetido_exception import TipoAtendimentoRepetidoException
from exceptions.tipo_atendimento_inexistente_exception import TipoAtendimentoInexistenteException
from dao.dao_tipo_atendimento import TipoAtendimentoDAO

if TYPE_CHECKING:
    from controle.controlador_sistema import ControladorSistema

class ControladorTiposAtendimento:
    def __init__(self, controlador_sistema: ControladorSistema) -> None:
        self.__controlador_sistema = controlador_sistema
        self.__tela_tipo_atendimento = TelaTipoAtendimento()
        self.__tipo_atendimento_dao = TipoAtendimentoDAO()

    def pega_tipo_atendimento_por_codigo(self, codigo: str) -> TipoAtendimento | None:
        return self.__tipo_atendimento_dao.get(codigo)

    def __dados_do_tipo_atendimento(self, tipo_atendimento: TipoAtendimento) -> dict:
        return {'codigo': tipo_atendimento.codigo,
                'nome': tipo_atendimento.nome}

    def __seleciona_tipo_atendimento(self) -> TipoAtendimento | None:
        tipos_atendimento = list(self.__tipo_atendimento_dao.get_all())
        if not tipos_atendimento:
            self.__tela_tipo_atendimento.mostra_mensagem('Nenhum tipo de atendimento cadastrado.')
            return

        lista = [self.__dados_do_tipo_atendimento(tp) for tp in tipos_atendimento]
        codigo = self.__tela_tipo_atendimento.seleciona_tipo_atendimento(lista)
        if codigo is None:
            return

        try:
            tipo_atendimento = self.pega_tipo_atendimento_por_codigo(codigo)
            if tipo_atendimento is None:
                raise TipoAtendimentoInexistenteException(codigo)
            return tipo_atendimento
        except TipoAtendimentoInexistenteException as e:
            self.__tela_tipo_atendimento.mostra_mensagem(e)
            return

    def pega_tipos_atendimento(self) -> list:
        return list(self.__tipo_atendimento_dao.get_all())

    def incluir_tipo_atendimento(self) -> None:
        dados_tipo_atendimento = self.__tela_tipo_atendimento.pega_dados_tipo_atendimento()
        if dados_tipo_atendimento is None:
            return
        try:
            if self.pega_tipo_atendimento_por_codigo(dados_tipo_atendimento['codigo']) is not None:
                raise TipoAtendimentoRepetidoException(dados_tipo_atendimento['codigo'])
            tipo_atendimento = TipoAtendimento(dados_tipo_atendimento['codigo'], dados_tipo_atendimento['nome'])
            self.__tipo_atendimento_dao.add(tipo_atendimento)
            self.__tela_tipo_atendimento.mostra_mensagem('Tipo de Atendimento adicionado com sucesso!')
        except TipoAtendimentoRepetidoException as e:
            self.__tela_tipo_atendimento.mostra_mensagem(e)

    def alterar_tipo_atendimento(self) -> None:
        tipo_atendimento = self.__seleciona_tipo_atendimento()
        if tipo_atendimento is None:
            return

        codigo_antigo = tipo_atendimento.codigo
        dados = self.__tela_tipo_atendimento.pega_dados_tipo_atendimento(self.__dados_do_tipo_atendimento(tipo_atendimento))
        if dados is None:
            return

        novo_codigo = dados['codigo']
        try:
            if novo_codigo != codigo_antigo and self.pega_tipo_atendimento_por_codigo(novo_codigo) is not None:
                raise TipoAtendimentoRepetidoException(novo_codigo)

            tipo_atendimento.codigo = dados['codigo']
            tipo_atendimento.nome = dados['nome']

            if novo_codigo != codigo_antigo:
                self.__tipo_atendimento_dao.remove(codigo_antigo)

            self.__tipo_atendimento_dao.add(tipo_atendimento)
            self.__tela_tipo_atendimento.mostra_mensagem('Tipo de atendimento alterado com sucesso!')

        except TipoAtendimentoRepetidoException as e:
            self.__tela_tipo_atendimento.mostra_mensagem(e)

    def lista_tipos_atendimento(self) -> None:
        tipos_atendimento = list(self.__tipo_atendimento_dao.get_all())
        if not tipos_atendimento:
            self.__tela_tipo_atendimento.mostra_mensagem('Nenhum tipo de atendimento cadastrado.')
            return

        self.__tela_tipo_atendimento.mostra_tipo_atendimento(self.__dados_do_tipo_atendimento(tp) for tp in tipos_atendimento)

    def excluir_tipo_atendimento(self) -> None:
        tipo_atendimento = self.__seleciona_tipo_atendimento()
        if tipo_atendimento is None:
            return

        if self.__tela_tipo_atendimento.confirma(f'Excluir o tipo de atendimento {tipo_atendimento.nome} com código {tipo_atendimento.codigo}?'):
            self.__tipo_atendimento_dao.remove(tipo_atendimento.codigo)
            self.__tela_tipo_atendimento.mostra_mensagem('Tipo de Atendimento removido com sucesso!')

    def retornar(self) -> None:
        self.__controlador_sistema.abre_tela()

    def abre_tela(self) -> None:
        lista_opcoes = {1: self.incluir_tipo_atendimento, 2: self.alterar_tipo_atendimento, 
                        3: self.lista_tipos_atendimento, 4: self.excluir_tipo_atendimento,
                        0: self.retornar}

        continua = True
        while continua:
            lista_opcoes[self.__tela_tipo_atendimento.tela_opcoes()]()

