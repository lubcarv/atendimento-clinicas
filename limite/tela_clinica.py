from limite.tela_abstrata import TelaAbstrata


class TelaClinica(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.menu('Clínicas', {1: 'Incluir', 2: 'Alterar', 3: 'Listar', 4: 'Excluir', 5: 'Vincular Profissional', 6: 'Desvincular Profissional', 0: 'Retornar'})

    def pega_dados_clinica(self, iniciais: dict = None) -> dict:
        campos = [('codigo', 'Código:'),
                  ('nome', 'Nome:'),
                  ('localizacao', 'Localização:'),
                  ('descricao', 'Descrição:'),
                  ('horario_abertura', 'Horário de Abertura (HH:MM)'),
                  ('horario_fechamento', 'Horário de Fechamento (HH:MM)')
        ]
        return self.formulario('Dados da Clínica', campos, self.__converte_clinica, iniciais)

    def __converte_clinica(self, valores: dict) -> dict:
        dados = {'codigo': self.converte_texto(valores['codigo'], 'Código'),
                 'nome': self.converte_texto(valores['nome'], 'Nome'),
                 'localizacao': self.converte_texto(valores['localizacao'], 'Localização'),
                 'descricao': self.converte_texto(valores['descricao'], 'Descrição'),
                 'horario_abertura': self.converte_horario(valores['horario_abertura'], 'Horário de Abertura'),
                 'horario_fechamento': self.converte_horario(valores['horario_fechamento'], 'Horário de Fechamento')}

        if dados['horario_abertura'] >= dados['horario_fechamento']:
            raise ValueError('O horário de abertura precisa ser menor que o de fechamento')
        return dados

    def __resumo(self, dados: dict) -> str:
        return f'Código: {dados['codigo']} | Nome: {dados['nome']} | Localização: {dados['localizacao']}'
    
    def mostra_clinicas(self, clinicas: list) -> None:
        linhas = []
        for c in clinicas: 
            profissionais = ', '.join(c['profissionais']) or 'Nenhum profissional vinculado'
            linhas += [f'Código: {c['codigo']}',
                        f'Nome: {c['nome']}',
                        f'Localização: {c['localizacao']}',
                        f'Descricao: {c['descricao']}',
                        f'Horário: {c['horario_abertura']} às {c['horario_fechamento']}',
                        f'Profissionais: {profissionais}',
                        '']
        self.mostra_lista('Clínicas', linhas)

    def seleciona_clinica(self, clinicas: list) -> str:
        opcoes = {dados['codigo']: self.__resumo(dados) for dados in clinicas}
        return self.seleciona('Selecione a clínica', opcoes)

    def pega_cpf_profissional(self) -> str | None:
        dados = self.formulario('Vincular Profissional', [('cpf', 'CPF do profissional:')], lambda valores: {'cpf': self.converte_CPF(valores['cpf'], 'CPF')})
        if dados is None:
            return None
        return dados['cpf']

    def seleciona_profissional(self, profissionais: dict) -> str | None:
        return self.seleciona('Selecione o profissional', profissionais)
    

        
