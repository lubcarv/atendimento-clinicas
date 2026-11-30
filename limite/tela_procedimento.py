from __future__ import annotations
from limite.tela_abstrata import TelaAbstrata


class TelaProcedimento(TelaAbstrata):

    def tela_opcoes(self) -> int:
        return self.menu('Procedimentos', {1: 'Incluir', 2: 'Alterar', 3: 'Listar', 4: 'Excluir', 0: 'Retornar'})

    def pega_dados_procedimento(self, atuais: dict = None, buscas: dict = None) -> dict | None:
        """Sem atuais: inclusão, pede também o código.
        Com atuais: alteração, com os dados de agora já preenchidos (o código não muda).
        buscas: cadastros que o botão Buscar lista ao lado do campo ({chave: {código: nome}})."""
        campos = [('descricao', 'Descrição'),
                  ('custo', 'Custo (R$)'),
                  ('cpf_profissional', 'CPF do profissional')]
        if atuais is None:
            campos.insert(0, ('codigo', 'Código do procedimento'))
            return self.formulario('Incluir procedimento', campos, self.__converte_procedimento, buscas=buscas)

        iniciais = {'descricao': atuais['descricao'],
                    'custo': f"{atuais['custo']:.2f}",
                    'cpf_profissional': atuais['cpf_profissional']}
        return self.formulario(f"Alterar procedimento {atuais['codigo']}", campos,
                               self.__converte_procedimento, iniciais, buscas)

    def __converte_procedimento(self, valores: dict) -> dict:
        dados = {'descricao': self.converte_texto(valores['descricao'], 'Descrição'),
                 'custo': self.converte_valor(valores['custo'], 'Custo'),
                 'cpf_profissional': self.converte_CPF(valores['cpf_profissional'], 'CPF do profissional')}
        if 'codigo' in valores:
            dados['codigo'] = self.converte_texto(valores['codigo'], 'Código do procedimento')
        return dados

    def __resumo(self, dados: dict) -> str:
        return (f"{dados['codigo']} | {dados['descricao']} | R$ {dados['custo']:.2f} | "
                f"Profissional: {dados['profissional']}")

    def seleciona_procedimento(self, procedimentos: list) -> str | None:
        opcoes = {dados['codigo']: self.__resumo(dados) for dados in procedimentos}
        return self.seleciona('Selecione o procedimento', opcoes)

    def mostra_procedimentos(self, codigo_atendimento: str, procedimentos: list) -> None:
        linhas = [self.__resumo(dados) for dados in procedimentos]
        self.mostra_lista(f'Procedimentos do atendimento {codigo_atendimento}', linhas)

    def confirma_exclusao(self, codigo: str) -> bool:
        return self.confirma(f'Excluir o procedimento {codigo}?')
