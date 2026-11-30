from limite.tela_abstrata import TelaAbstrata
from datetime import datetime

class TelaPaciente(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.menu('Pacientes', {1: 'Incluir', 2: 'Alterar', 3: 'Listar', 4: 'Excluir', 0: 'Retornar'})

    def pega_dados_paciente(self, iniciais: dict = None) -> dict:
        campos = [('nome', 'Nome:'),
                  ('celular', 'Celular:'),
                  ('cpf', 'CPF:'),
                  ('data_nascimento','Data de Nascimento (dd/mm/aaaa):')]
        return self.formulario('Dados do Paciente', campos, self.__converte_paciente, iniciais)

    def __converte_paciente(self, valores: dict) -> dict:
        nome = self.converte_texto(valores['nome'], 'Nome')
        celular = self.converte_texto(valores['celular'], 'Celular')
        cpf = self.converte_CPF(valores['cpf'], 'CPF')
        data_nascimento = self.converte_data(valores['data_nascimento'], 'Data de Nascimento')

        return {'nome': nome,
                'celular': celular,
                'cpf': cpf,
                'data_nascimento': data_nascimento}

    def __resumo(self, dados: dict) -> str:
        return f'CPF: {dados['cpf']} | Nome: {dados['nome']} | Celular: {dados['celular']}'

    def mostra_pacientes(self, pacientes: list) -> None:
        linhas = []
        for p in pacientes:
            linhas += [f'Nome: {p['nome']}',
                       f'Celular: {p['celular']}',
                       f'CPF: {p['cpf']}',
                       f'Data de Nascimento: {p['data_nascimento']}',
                       '']
        self.mostra_lista('Pacientes', linhas)

    def seleciona_paciente(self, pacientes: list) -> str:
        opcoes = {dados['cpf']: self.__resumo(dados) for dados in pacientes}
        return self.seleciona('Selecione o paciente', opcoes)


    