from limite.tela_abstrata import TelaAbstrata
from datetime import datetime

class TelaPaciente(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.menu('Pacientes', {1: 'Incluir', 2: 'Alterar', 3: 'Listar', 4: 'Excluir', 0: 'Retornar'})

    def pega_dados_paciente(self) -> dict:
        campos = [('nome', 'Nome:'),
                  ('celular', 'Celular:'),
                  ('cpf', 'CPF:'),
                  ('data_nascimento','Data de Nascimento (dd/mm/aaaa):')]
        return self.formulario('Dados do Paciente', campos, self.__conv)

    def __converte_paciente(self, valores: dict) -> dict:
        nome = valores['nome'].strip()
        celular = valores['celular'].strip()

        if not nome or not celular:
            raise ValueError('Preencha o nome e o celular.')

        cpf = self.converte_CPF(valores['cpf'])

        try:
            data_nascimento = datetime.strptime(valores['data_nascimento'].strip(), '%d/%m/%Y').date()
        except ValueError:
            raise ValueError('Data inválida. Use dd/mm/aaaa.')

        return {'nome': nome,
                'celular': celular,
                'cpf': cpf,
                'data_nascimento': data_nascimento}

    def mostra_paciente(self, dados_paciente: dict) -> None:
        print(f'NOME DO PACIENTE: {dados_paciente['nome']}')
        print(f'CELULAR DO PACIENTE: {dados_paciente['celular']}')
        print(f'CPF: {dados_paciente['cpf']}')
        print(f'DATA DE NASCIMENTO (dd/mm/aaaa): {dados_paciente['data_nascimento']}')
        print('\n')

    def seleciona_paciente(self) -> str:
        cpf = self.le_CPF('CPF do paciente que deseja selecionar: ')
        return cpf


    