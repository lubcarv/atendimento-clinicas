from __future__ import annotations
from limite.tela_abstrata import TelaAbstrata


class TelaPagamento(TelaAbstrata):

    def tela_opcoes(self) -> int:
        return self.menu('Pagamentos', {1: 'Incluir', 2: 'Alterar', 3: 'Listar', 4: 'Excluir', 0: 'Retornar'})

    def seleciona_modalidade(self) -> int | None:
        """1 - Dinheiro, 2 - PIX, 3 - Cartão de crédito. Devolve None se cancelar."""
        opcao = self.menu('Modalidade do pagamento',
                          {1: 'Dinheiro', 2: 'PIX', 3: 'Cartão de crédito', 0: 'Cancelar'})
        if opcao == 0:
            return None
        return opcao

    def pega_dados_pagamento(self, modalidade: int, atuais: dict = None) -> dict | None:
        """Os campos mudam conforme a modalidade.
        Sem atuais: inclusão, pede também o código.
        Com atuais: alteração, com os dados de agora já preenchidos (o código e a modalidade não mudam)."""
        campos = [('data', 'Data do pagamento (dd/mm/aaaa)'),
                  ('valor_pago', 'Valor pago (R$)')]
        if modalidade == 2:
            campos.append(('cpf_pagador', 'CPF do pagador'))
        elif modalidade == 3:
            campos.append(('numero_cartao', 'Número do cartão'))
            campos.append(('bandeira', 'Bandeira'))

        if atuais is None:
            campos.insert(0, ('codigo', 'Código do pagamento'))
            return self.formulario('Incluir pagamento', campos, self.__converte_pagamento)

        iniciais = {'data': atuais['data'].strftime('%d/%m/%Y'),
                    'valor_pago': f"{atuais['valor_pago']:.2f}"}
        for chave in ('cpf_pagador', 'numero_cartao', 'bandeira'):
            if chave in atuais:
                iniciais[chave] = atuais[chave]
        return self.formulario(f"Alterar pagamento {atuais['codigo']}", campos,
                               self.__converte_pagamento, iniciais)

    def __converte_pagamento(self, valores: dict) -> dict:
        dados = {'data': self.converte_data(valores['data'], 'Data do pagamento'),
                 'valor_pago': self.converte_valor(valores['valor_pago'], 'Valor pago')}
        if 'codigo' in valores:
            dados['codigo'] = self.converte_texto(valores['codigo'], 'Código do pagamento')
        if 'cpf_pagador' in valores:
            dados['cpf_pagador'] = self.converte_CPF(valores['cpf_pagador'], 'CPF do pagador')
        if 'numero_cartao' in valores:
            dados['numero_cartao'] = self.converte_texto(valores['numero_cartao'], 'Número do cartão')
            dados['bandeira'] = self.converte_texto(valores['bandeira'], 'Bandeira')
        return dados

    def __resumo(self, dados: dict) -> str:
        return (f"{dados['codigo']} | {dados['modalidade']} | {dados['data'].strftime('%d/%m/%Y')} | "
                f"R$ {dados['valor_pago']:.2f}")

    def seleciona_pagamento(self, pagamentos: list) -> str | None:
        opcoes = {dados['codigo']: self.__resumo(dados) for dados in pagamentos}
        return self.seleciona('Selecione o pagamento', opcoes)

    def mostra_pagamentos(self, codigo_atendimento: str, pagamentos: list, valor_restante: float) -> None:
        linhas = [self.__resumo(dados) for dados in pagamentos]
        linhas.append('')
        linhas.append(f'Valor restante: R$ {valor_restante:.2f}')
        self.mostra_lista(f'Pagamentos do atendimento {codigo_atendimento}', linhas)

    def confirma_exclusao(self, codigo: str) -> bool:
        return self.confirma(f'Excluir o pagamento {codigo}?')
