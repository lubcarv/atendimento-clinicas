from limite.tela_abstrata import TelaAbstrata

class TelaProfissional(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.menu('Profissionais', {1: 'Incluir', 2: 'Alterar', 3: 'Listar', 4: 'Excluir', 0: 'Retornar'})

    def pega_dados_profissional(self, iniciais: dict = None) -> dict:
        campos = [('nome', 'Nome:'),
                          ('celular', 'Celular:'),
                          ('cpf', 'CPF:'),
                          ('data_nascimento','Data de Nascimento (dd/mm/aaaa):'),
                          ('especialidade', 'Especialidade:'),
                          ('registro_profissional', 'Registro Profissional:')]
        return self.formulario('Dados do Profissional', campos, self.__converte_profissional, iniciais)

    def __converte_profissional(self, valores: dict) -> dict:
        nome = self.converte_texto(valores['nome'], 'Nome')
        celular = self.converte_texto(valores['celular'], 'Celular')
        cpf = self.converte_CPF(valores['cpf'], 'CPF')
        data_nascimento = self.converte_data(valores['data_nascimento'], 'Data de Nascimento')
        especialidade = self.converte_texto(valores['especialidade'], 'Especialidade')
        registro_profissional = self.converte_texto(valores['registro_profissional'], 'Registro Profissional')

        return {'nome': nome,
                'celular': celular,
                'cpf': cpf,
                'data_nascimento': data_nascimento,
                'especialidade': especialidade,
                'registro_profissional': registro_profissional}

    def __resumo(self, dados: dict) -> str:
        return f'CPF: {dados['cpf']} | Nome: {dados['nome']} | Celular: {dados['celular']}'

    def mostra_profissional(self, profissionais: list) -> None:
        linhas = []
        for p in profissionais:
            linhas += [f'Nome: {p['nome']}',
                       f'Celular: {p['celular']}',
                       f'CPF: {p['cpf']}',
                       f'Data de Nascimento: {p['data_nascimento']}',
                       f'Especialidade: {p['especialidade']}',
                       f'Registro Profissional: {p['registro_profissional']}',
                       '']
        self.mostra_lista('Profissionais', linhas)

    def seleciona_profissional(self, profissionais: list) -> str:
        opcoes = {dados['cpf']: self.__resumo(dados) for dados in profissionais}
        return self.seleciona('Selecione o profissional', opcoes)


        