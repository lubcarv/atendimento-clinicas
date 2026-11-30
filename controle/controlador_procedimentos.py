from __future__ import annotations
from typing import TYPE_CHECKING
from exceptions.atendimento_inexistente_exception import AtendimentoInexistenteException
from limite.tela_procedimento import TelaProcedimento
from exceptions.procedimento_repetido_exception import ProcedimentoRepetidoException
from exceptions.procedimento_inexistente_exception import ProcedimentoInexistenteException
from exceptions.profissional_inexistente_exception import ProfissionalInexistenteException

if TYPE_CHECKING:
    from controlador_sistema import ControladorSistema
    from entidade.atendimento import Atendimento
    from entidade.procedimento import Procedimento

class ControladorProcedimentos:

    def __init__(self, controlador_sistema: ControladorSistema) -> None:
        self.__controlador_sistema = controlador_sistema
        self.__tela_procedimento = TelaProcedimento()
        self.__continua = True

    def pega_procedimento_por_codigo(self, atendimento: Atendimento, codigo: str) -> Procedimento | None:
        for procedimento in atendimento.procedimentos:
            if procedimento.codigo == codigo:
                return procedimento
        return None

    # ---------- métodos auxiliares (privados)

    def __seleciona_atendimento(self) -> Atendimento | None:
        return self.__controlador_sistema.controlador_atendimentos().seleciona_atendimento()

    def __salva(self, atendimento: Atendimento) -> None:
        # O procedimento é gravado dentro do atendimento, então quem regrava é o DAO de atendimentos.
        self.__controlador_sistema.controlador_atendimentos().salva_atendimento(atendimento)

    def __dados_procedimentos(self, atendimento: Atendimento) -> list:
        return [{"codigo": procedimento.codigo,
                 "descricao": procedimento.descricao,
                 "custo": procedimento.custo,
                 "profissional": procedimento.profissional.nome,
                 "cpf_profissional": procedimento.profissional.cpf}
                for procedimento in atendimento.procedimentos]

    def __seleciona_procedimento(self, atendimento: Atendimento) -> Procedimento | None:
        if not atendimento.procedimentos:
            raise ValueError("Nenhum procedimento registrado neste atendimento.")
        codigo = self.__tela_procedimento.seleciona_procedimento(self.__dados_procedimentos(atendimento))
        if codigo is None:
            return None
        procedimento = self.pega_procedimento_por_codigo(atendimento, codigo)
        if procedimento is None:
            raise ProcedimentoInexistenteException(codigo)
        return procedimento

    def __opcoes_de_busca(self) -> dict:
        """CPFs e nomes dos profissionais, para o botão Buscar do formulário de procedimento."""
        profissionais = self.__controlador_sistema.controlador_profissionais().pega_profissionais()
        return {'cpf_profissional': {p.cpf: p.nome for p in profissionais}}

    def __busca_profissional(self, cpf: str):
        profissional = self.__controlador_sistema.controlador_profissionais().pega_profissional_por_cpf(cpf)
        if profissional is None:
            raise ProfissionalInexistenteException(cpf)
        return profissional

    # ---------- CRUD

    def incluir_procedimento(self) -> None:
        try:
            atendimento = self.__seleciona_atendimento()
            if atendimento is None:
                return
            dados = self.__tela_procedimento.pega_dados_procedimento(buscas=self.__opcoes_de_busca())
            if dados is None:
                return
            if self.pega_procedimento_por_codigo(atendimento, dados["codigo"]) is not None:
                raise ProcedimentoRepetidoException(dados["codigo"])

            profissional = self.__busca_profissional(dados["cpf_profissional"])
            atendimento.incluir_procedimento(dados["codigo"], dados["descricao"], dados["custo"], profissional)
            self.__salva(atendimento)
            self.__tela_procedimento.mostra_mensagem(
                f"Procedimento incluído com sucesso.\nTotal do atendimento: R$ {atendimento.valor_total():.2f}")

        except (AtendimentoInexistenteException, ProcedimentoRepetidoException,
                ProfissionalInexistenteException, TypeError, ValueError) as e:
            self.__tela_procedimento.mostra_mensagem(e)

    def lista_procedimentos(self) -> None:
        try:
            atendimento = self.__seleciona_atendimento()
            if atendimento is None:
                return
            if not atendimento.procedimentos:
                raise ValueError("Nenhum procedimento registrado neste atendimento.")
            self.__tela_procedimento.mostra_procedimentos(atendimento.codigo, self.__dados_procedimentos(atendimento))
        except (AtendimentoInexistenteException, ValueError) as e:
            self.__tela_procedimento.mostra_mensagem(e)

    def alterar_procedimento(self) -> None:
        try:
            atendimento = self.__seleciona_atendimento()
            if atendimento is None:
                return
            procedimento = self.__seleciona_procedimento(atendimento)
            if procedimento is None:
                return

            dados = self.__tela_procedimento.pega_dados_procedimento({
                "codigo": procedimento.codigo,
                "descricao": procedimento.descricao,
                "custo": procedimento.custo,
                "cpf_profissional": procedimento.profissional.cpf}, self.__opcoes_de_busca())
            if dados is None:
                return
            profissional = self.__busca_profissional(dados["cpf_profissional"])

            novo_total = atendimento.valor_total() - procedimento.custo + dados["custo"]
            if novo_total < atendimento.valor_pago():
                raise ValueError("Com esse custo, o total do atendimento ficaria menor que o valor já pago.")

            procedimento.custo = dados["custo"]
            procedimento.descricao = dados["descricao"]
            procedimento.profissional = profissional
            self.__salva(atendimento)
            self.__tela_procedimento.mostra_mensagem("Procedimento alterado com sucesso.")
        except (AtendimentoInexistenteException, ProcedimentoInexistenteException,
                ProfissionalInexistenteException, TypeError, ValueError) as e:
            self.__tela_procedimento.mostra_mensagem(e)

    def excluir_procedimento(self) -> None:
        try:
            atendimento = self.__seleciona_atendimento()
            if atendimento is None:
                return
            procedimento = self.__seleciona_procedimento(atendimento)
            if procedimento is None:
                return
            if not self.__tela_procedimento.confirma_exclusao(procedimento.codigo):
                return
            atendimento.excluir_procedimento(procedimento)
            self.__salva(atendimento)
            self.__tela_procedimento.mostra_mensagem("Procedimento excluído.")
        except (AtendimentoInexistenteException, ProcedimentoInexistenteException, ValueError) as e:
            self.__tela_procedimento.mostra_mensagem(e)

    def retornar(self) -> None:
        self.__continua = False

    def abre_tela(self) -> None:
        lista_opcoes = {1: self.incluir_procedimento, 2: self.alterar_procedimento,
                        3: self.lista_procedimentos, 4: self.excluir_procedimento,
                        0: self.retornar}
        self.__continua = True
        while self.__continua:
            lista_opcoes[self.__tela_procedimento.tela_opcoes()]()
