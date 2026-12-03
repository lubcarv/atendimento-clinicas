from limite.tela_abstrata import TelaAbstrata

class TelaTipoAtendimento(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.menu('Tipos de Atendimento', {1: 'Incluir', 2: 'Alterar', 3: 'Listar', 4: 'Excluir', 0: 'Retornar'})


    def pega_dados_tipo_atendimento(self, iniciais: dict = None) -> dict:
        campos = [('codigo', 'Código:'),
                  ('nome', 'Nome:')]

        return self.formulario('Dados do Tipo de Atendimento', campos, self.__converte_tipo_atendimento, iniciais)

    def __converte_tipo_atendimento(self, valores: dict) -> dict:
        dados = {'codigo': self.converte_texto(valores['codigo'], 'Código'),
                 'nome': self.converte_texto(valores['nome'], 'Nome')}

        return dados

    def __resumo(self, dados: dict) -> str:
        return f'Código: {dados['codigo']} | Nome: {dados['nome']}'

    def mostra_tipo_atendimento(self, tipos_atendimento) -> None:
        linhas = []
        for tp in tipos_atendimento:
            linhas += [f'Código: {tp['codigo']}',
                       f'Nome: {tp['nome']}',
                       '']
        self.mostra_lista('Tipos de Atendimento', linhas)

    def seleciona_tipo_atendimento(self, tipos_atendimento: list) -> int:
        opcoes = {dados['codigo']: self.__resumo(dados) for dados in tipos_atendimento}
        return self.seleciona('Selecione o tipo de atendimento', opcoes)

    