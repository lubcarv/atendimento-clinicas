from __future__ import annotations
from typing import TYPE_CHECKING
from limite.tela_pagamento import TelaPagamento
from entidade.pagamento_pix import PagamentoPix
from entidade.pagamento_cartao import PagamentoCartao
from exceptions.atendimento_inexistente_exception import AtendimentoInexistenteException
from exceptions.pagamento_repetido_exception import PagamentoRepetidoException
from exceptions.pagamento_inexistente_exception import PagamentoInexistenteException
from exceptions.pagamento_apos_atendimento_exception import PagamentoAposAtendimentoException
from exceptions.valor_pago_excedente_exception import ValorPagoExcedenteException

if TYPE_CHECKING:
    from controle.controlador_sistema import ControladorSistema
    from entidade.pagamento import Pagamento
    from entidade.atendimento import Atendimento

class ControladorPagamentos:

    def __init__(self, controlador_sistema: ControladorSistema) -> None:
        self.__controlador_sistema = controlador_sistema
        self.__tela_pagamento = TelaPagamento()
        self.__continua = True

    def pega_pagamento_por_codigo(self, atendimento: Atendimento, codigo: str) -> Pagamento | None:
        for pagamento in atendimento.pagamentos:
            if pagamento.codigo == codigo:
                return pagamento
        return None

    # ---------- métodos auxiliares (privados)

    def __seleciona_atendimento(self) -> Atendimento | None:
        return self.__controlador_sistema.controlador_atendimentos().seleciona_atendimento()

    def __salva(self, atendimento: Atendimento) -> None:
        # O pagamento é gravado dentro do atendimento, então quem regrava é o DAO de atendimentos.
        self.__controlador_sistema.controlador_atendimentos().salva_atendimento(atendimento)

    def __dados_pagamentos(self, atendimento: Atendimento) -> list:
        return [{"codigo": pagamento.codigo,
                 "modalidade": pagamento.modalidade(),
                 "data": pagamento.data,
                 "valor_pago": pagamento.valor_pago}
                for pagamento in atendimento.pagamentos]

    def __seleciona_pagamento(self, atendimento: Atendimento) -> Pagamento | None:
        if not atendimento.pagamentos:
            raise ValueError("Nenhum pagamento registrado neste atendimento.")
        codigo = self.__tela_pagamento.seleciona_pagamento(self.__dados_pagamentos(atendimento))
        if codigo is None:
            return None
        pagamento = self.pega_pagamento_por_codigo(atendimento, codigo)
        if pagamento is None:
            raise PagamentoInexistenteException(codigo)
        return pagamento

    def __modalidade_de(self, pagamento: Pagamento) -> int:
        if isinstance(pagamento, PagamentoPix):
            return 2
        if isinstance(pagamento, PagamentoCartao):
            return 3
        return 1

    # ---------- CRUD

    def incluir_pagamento(self) -> None:
        try:
            atendimento = self.__seleciona_atendimento()
            if atendimento is None:
                return
            modalidade = self.__tela_pagamento.seleciona_modalidade()
            if modalidade is None:
                return
            dados = self.__tela_pagamento.pega_dados_pagamento(modalidade)
            if dados is None:
                return
            if self.pega_pagamento_por_codigo(atendimento, dados["codigo"]) is not None:
                raise PagamentoRepetidoException(dados["codigo"])

            if modalidade == 1:
                atendimento.incluir_pagamento_dinheiro(dados["codigo"], dados["data"], dados["valor_pago"])
            elif modalidade == 2:
                atendimento.incluir_pagamento_pix(dados["codigo"], dados["data"], dados["valor_pago"],
                                                  dados["cpf_pagador"])
            else:
                atendimento.incluir_pagamento_cartao(dados["codigo"], dados["data"], dados["valor_pago"],
                                                     dados["numero_cartao"], dados["bandeira"])
            self.__salva(atendimento)
            self.__tela_pagamento.mostra_mensagem(
                f"Pagamento incluído com sucesso.\nValor restante: R$ {atendimento.valor_restante():.2f}")

        except (AtendimentoInexistenteException, PagamentoRepetidoException,
                PagamentoAposAtendimentoException, ValorPagoExcedenteException,
                TypeError, ValueError) as e:
            self.__tela_pagamento.mostra_mensagem(e)

    def alterar_pagamento(self) -> None:
        try:
            atendimento = self.__seleciona_atendimento()
            if atendimento is None:
                return
            pagamento = self.__seleciona_pagamento(atendimento)
            if pagamento is None:
                return

            modalidade = self.__modalidade_de(pagamento)
            atuais = {"codigo": pagamento.codigo, "data": pagamento.data, "valor_pago": pagamento.valor_pago}
            if modalidade == 2:
                atuais["cpf_pagador"] = pagamento.cpf_pagador
            elif modalidade == 3:
                atuais["numero_cartao"] = pagamento.numero_cartao
                atuais["bandeira"] = pagamento.bandeira
            dados = self.__tela_pagamento.pega_dados_pagamento(modalidade, atuais)
            if dados is None:
                return

            # As regras são conferidas ANTES de mudar qualquer coisa.
            if dados["data"] > atendimento.data:
                raise PagamentoAposAtendimentoException(dados["data"], atendimento.data)
            if dados["valor_pago"] <= 0:
                raise ValueError("O valor pago deve ser maior que zero.")
            limite = atendimento.valor_restante() + pagamento.valor_pago
            if dados["valor_pago"] > limite:
                raise ValorPagoExcedenteException(dados["valor_pago"], limite)

            # O número do cartão é o único setter que ainda pode recusar, por isso vem primeiro.
            if modalidade == 3:
                pagamento.numero_cartao = dados["numero_cartao"]
                pagamento.bandeira = dados["bandeira"]
            elif modalidade == 2:
                pagamento.cpf_pagador = dados["cpf_pagador"]
            pagamento.valor_pago = dados["valor_pago"]
            pagamento.data = dados["data"]
            self.__salva(atendimento)
            self.__tela_pagamento.mostra_mensagem(
                f"Pagamento alterado com sucesso.\nValor restante: R$ {atendimento.valor_restante():.2f}")

        except (AtendimentoInexistenteException, PagamentoInexistenteException,
                PagamentoAposAtendimentoException, ValorPagoExcedenteException,
                TypeError, ValueError) as e:
            self.__tela_pagamento.mostra_mensagem(e)

    def lista_pagamentos(self) -> None:
        try:
            atendimento = self.__seleciona_atendimento()
            if atendimento is None:
                return
            if not atendimento.pagamentos:
                raise ValueError("Nenhum pagamento registrado neste atendimento.")
            self.__tela_pagamento.mostra_pagamentos(atendimento.codigo, self.__dados_pagamentos(atendimento),
                                                    atendimento.valor_restante())
        except (AtendimentoInexistenteException, ValueError) as e:
            self.__tela_pagamento.mostra_mensagem(e)

    def excluir_pagamento(self) -> None:
        try:
            atendimento = self.__seleciona_atendimento()
            if atendimento is None:
                return
            pagamento = self.__seleciona_pagamento(atendimento)
            if pagamento is None:
                return
            if not self.__tela_pagamento.confirma_exclusao(pagamento.codigo):
                return
            atendimento.excluir_pagamento(pagamento)
            self.__salva(atendimento)
            self.__tela_pagamento.mostra_mensagem(
                f"Pagamento excluído.\nValor restante: R$ {atendimento.valor_restante():.2f}")
        except (AtendimentoInexistenteException, PagamentoInexistenteException, ValueError) as e:
            self.__tela_pagamento.mostra_mensagem(e)

    def retornar(self) -> None:
        self.__continua = False

    def abre_tela(self) -> None:
        lista_opcoes = {1: self.incluir_pagamento, 2: self.alterar_pagamento,
                        3: self.lista_pagamentos, 4: self.excluir_pagamento,
                        0: self.retornar}
        self.__continua = True
        while self.__continua:
            lista_opcoes[self.__tela_pagamento.tela_opcoes()]()
