from __future__ import annotations
from limite.tela_abstrata import TelaAbstrata


class TelaAtendimento(TelaAbstrata):

    def tela_opcoes(self) -> int:
        return self.menu('Atendimentos', {1: 'Incluir', 2: 'Alterar', 3: 'Listar', 4: 'Excluir', 0: 'Retornar'})

    def pega_dados_atendimento(self, atuais: dict = None, buscas: dict = None) -> dict | None:
        """Sem atuais: inclusão, pede também o código.
        Com atuais: alteração, com os dados de agora já preenchidos (o código não muda).
        buscas: cadastros que o botão Buscar lista ao lado de cada campo ({chave: {código: nome}})."""
        campos = [('cpf_paciente', 'CPF do paciente'),
                  ('cpf_profissional', 'CPF do profissional'),
                  ('codigo_clinica', 'Código da clínica'),
                  ('codigo_tipo_atendimento', 'Código do tipo de atendimento'),
                  ('data', 'Data (dd/mm/aaaa)'),
                  ('horario_inicio', 'Horário de início (hh:mm)'),
                  ('horario_fim', 'Horário de fim (hh:mm)'),
                  ('valor', 'Valor do atendimento (R$)')]
        if atuais is None:
            campos.insert(0, ('codigo', 'Código do atendimento'))
            return self.formulario('Incluir atendimento', campos, self.__converte_atendimento, buscas=buscas)

        iniciais = {'cpf_paciente': atuais['cpf_paciente'],
                    'cpf_profissional': atuais['cpf_profissional'],
                    'codigo_clinica': atuais['codigo_clinica'],
                    'codigo_tipo_atendimento': atuais['codigo_tipo_atendimento'],
                    'data': atuais['data'].strftime('%d/%m/%Y'),
                    'horario_inicio': atuais['horario_inicio'].strftime('%H:%M'),
                    'horario_fim': atuais['horario_fim'].strftime('%H:%M'),
                    'valor': f"{atuais['valor']:.2f}"}
        return self.formulario(f"Alterar atendimento {atuais['codigo']}", campos,
                               self.__converte_atendimento, iniciais, buscas)

    def __converte_atendimento(self, valores: dict) -> dict:
        dados = {'cpf_paciente': self.converte_CPF(valores['cpf_paciente'], 'CPF do paciente'),
                 'cpf_profissional': self.converte_CPF(valores['cpf_profissional'], 'CPF do profissional'),
                 'codigo_clinica': self.converte_texto(valores['codigo_clinica'], 'Código da clínica'),
                 'codigo_tipo_atendimento': self.converte_texto(valores['codigo_tipo_atendimento'],
                                                                'Código do tipo de atendimento'),
                 'data': self.converte_data(valores['data'], 'Data'),
                 'horario_inicio': self.converte_horario(valores['horario_inicio'], 'Horário de início'),
                 'horario_fim': self.converte_horario(valores['horario_fim'], 'Horário de fim'),
                 'valor': self.converte_valor(valores['valor'], 'Valor do atendimento')}
        if 'codigo' in valores:
            dados['codigo'] = self.converte_texto(valores['codigo'], 'Código do atendimento')
        return dados

    def pega_dados_acompanhante(self) -> dict | None:
        campos = [('nome', 'Nome do acompanhante'),
                  ('celular', 'Celular'),
                  ('cpf', 'CPF'),
                  ('data_nascimento', 'Data de nascimento (dd/mm/aaaa)')]
        return self.formulario('Dados do acompanhante', campos, self.__converte_acompanhante)

    def __converte_acompanhante(self, valores: dict) -> dict:
        return {'nome': self.converte_texto(valores['nome'], 'Nome do acompanhante'),
                'celular': self.converte_texto(valores['celular'], 'Celular'),
                'cpf': self.converte_CPF(valores['cpf'], 'CPF'),
                'data_nascimento': self.converte_data(valores['data_nascimento'], 'Data de nascimento')}

    def pergunta_acompanhante(self, nome_paciente: str) -> bool:
        return self.confirma(f'O paciente {nome_paciente} é menor de idade e só pode ser atendido '
                             f'com um acompanhante maior de idade.\n'
                             f'Sem acompanhante, o atendimento não será registrado.\n\n'
                             f'Deseja informar o acompanhante agora?')

    def __resumo(self, dados: dict) -> str:
        return (f"{dados['codigo']} | {dados['data'].strftime('%d/%m/%Y')} | "
                f"{dados['horario_inicio'].strftime('%H:%M')} às {dados['horario_fim'].strftime('%H:%M')} | "
                f"{dados['paciente']} | {dados['profissional']} | {dados['clinica']}")

    def seleciona_atendimento(self, atendimentos: list) -> str | None:
        opcoes = {dados['codigo']: self.__resumo(dados) for dados in atendimentos}
        return self.seleciona('Selecione o atendimento', opcoes)

    def mostra_atendimentos(self, atendimentos: list) -> None:
        linhas = []
        for dados in atendimentos:
            linhas.append(self.__resumo(dados))
            linhas.append(f"    Acompanhante: {dados['acompanhante']} | Tipo: {dados['tipo_atendimento']}")
            linhas.append(f"    Atendimento: R$ {dados['valor']:.2f} | "
                          f"Procedimentos: R$ {dados['valor_procedimentos']:.2f} | "
                          f"Total: R$ {dados['valor_total']:.2f}")
            linhas.append(f"    Pago: R$ {dados['valor_pago']:.2f} | Restante: R$ {dados['valor_restante']:.2f}")
            linhas.append('')
        self.mostra_lista('Atendimentos', linhas)

    def confirma_exclusao(self, codigo: str) -> bool:
        return self.confirma(f'Excluir o atendimento {codigo}?\n'
                             f'Os procedimentos e pagamentos dele também serão excluídos.')
