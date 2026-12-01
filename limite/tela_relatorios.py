from limite.tela_abstrata import TelaAbstrata

class TelaRelatorio(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.menu('Relatórios', {1: 'Clínicas Com Mais Atendimentos', 2: 'Atendimentos Mais Caros e Mais Baratos', 3: 'Procedimentos Mais Realizados', 4: 'Procedimentos Mais Caros e Mais Baratos', 5: 'Listar Relatórios Salvos', 0: 'Retornar'})
    

    def mostra_relatorio(self, titulo: str, linhas: list) -> None:
        print(f'\n====== {titulo} ======')
        for linha in linhas:
            print(linha)

        print('=' * (len(titulo) + 14))

    def pega_dados_relatorio(self) -> tuple:
        campos = [('titulo', 'Título do Relatório:'),
                  ('qtd_linhas', 'Quantidade de linhas:')]
        return self.formulario('Novo relatório', campos, self.__converte_relatorio)

    def __converte_relatorio(self, valores: dict) -> tuple:
        titulo = self.converte_texto(valores['titulo'], 'Título')
        qtd_linhas = self.converte_inteiro(valores['qtd_linhas'], 'Quantidade de linhas')

        return titulo, qtd_linhas

    def __resumo(self, dados: dict) -> str:
        return f'{dados['titulo']} | {dados['data_geracao']} | {dados['qtd_linhas']} linhas'

    def seleciona_relatorio(self, relatorios: dict) -> int | None:
        opcoes = {dados['tipo']: self.__resumo(dados) for dados in relatorios}
        return self.seleciona('Selecione o relatório', opcoes)

    def mostra_relatorio(self, titulo: str, linhas: list) -> None:
        self.mostra_lista(titulo, linhas)

        