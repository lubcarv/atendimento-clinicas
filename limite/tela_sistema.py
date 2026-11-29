import FreeSimpleGUI as sg
from limite.tela_abstrata import TelaAbstrata


class TelaSistema(TelaAbstrata):

    def tela_opcoes(self) -> int:
        def botao(texto: str, numero: int) -> sg.Button:
            return sg.Button(texto, key=numero, size=(20, 1))

        layout = [
            [sg.Text('Sistema de Atendimento de Clínicas', font=('Helvetica', 16))],
            [sg.Frame('Cadastros', [[botao('Pacientes', 1), botao('Profissionais', 2)],
                                    [botao('Clínicas', 3), botao('Tipos de atendimento', 4)]])],
            [sg.Frame('Registros', [[botao('Atendimentos', 5), botao('Procedimentos', 6)],
                                    [botao('Pagamentos', 7)]])],
            [sg.Frame('Consultas', [[botao('Relatórios', 8)]])],
            [sg.Button('Finalizar sistema', key=0)]
        ]
        opcao, _ = self.abre_janela('Clínicas', layout)
        if opcao is None:
            return 0
        return opcao
