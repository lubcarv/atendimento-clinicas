from __future__ import annotations
import math
from datetime import datetime, date, time
from abc import ABC, abstractmethod
import FreeSimpleGUI as sg


class TelaAbstrata(ABC):

    def __init__(self) -> None:
        sg.theme('Reddit')
        sg.set_options(font=('Helvetica', 11))

    @abstractmethod
    def tela_opcoes(self) -> int:
        pass

    # ---------- Janelas

    def abre_janela(self, titulo: str, layout: list) -> tuple:
        """Cria a janela, espera um clique e fecha. Devolve (botao, valores).
        Se a janela for fechada no X, botao vem como None."""
        janela = sg.Window(titulo, layout)
        botao, valores = janela.read()
        janela.close()
        return botao, valores

    def menu(self, titulo: str, opcoes: dict) -> int:
        """Menu com um botão por opção. opcoes: {número: texto}.
        Fechar no X conta como 0 (retornar)."""
        layout = [[sg.Text(titulo, font=('Helvetica', 15))]]
        for numero, texto in opcoes.items():
            layout.append([sg.Button(texto, key=numero, size=(28, 1))])
        botao, _ = self.abre_janela(titulo, layout)
        if botao is None:
            return 0
        return botao

    def formulario(self, titulo: str, campos: list, converte, iniciais: dict = None) -> dict | None:
        """Formulário com um campo de texto por item de campos: [(chave, rótulo), ...].
        converte recebe os textos digitados e devolve o dicionário pronto, ou lança ValueError.
        Se der erro, mostra a mensagem e reabre a janela com o que já foi digitado.
        iniciais (opcional) preenche os campos, por exemplo com os dados atuais num alterar.
        Devolve None se o usuário cancelar ou fechar no X."""
        valores = dict(iniciais) if iniciais else {}
        while True:
            layout = [[sg.Text(titulo, font=('Helvetica', 15))]]
            for chave, rotulo in campos:
                layout.append([sg.Text(rotulo, size=(30, 1)),
                               sg.InputText(valores.get(chave, ''), key=chave, size=(30, 1))])
            layout.append([sg.Button('Confirmar'), sg.Button('Cancelar')])

            botao, valores = self.abre_janela(titulo, layout)
            if botao != 'Confirmar':
                return None
            try:
                return converte(valores)
            except ValueError as erro:
                self.mostra_mensagem(erro)

    def seleciona(self, titulo: str, opcoes: dict) -> str | None:
        """Lista para o usuário escolher um item com o mouse. opcoes: {código: texto mostrado}.
        Devolve o código escolhido, ou None se cancelar ou fechar no X."""
        codigos = list(opcoes.keys())
        textos = list(opcoes.values())
        while True:
            layout = [[sg.Text(titulo, font=('Helvetica', 15))],
                      [sg.Listbox(textos, size=(90, 10), key='escolha')],
                      [sg.Button('Selecionar'), sg.Button('Cancelar')]]
            botao, valores = self.abre_janela(titulo, layout)
            if botao != 'Selecionar':
                return None
            if valores['escolha']:
                return codigos[textos.index(valores['escolha'][0])]
            self.mostra_mensagem('Selecione um item da lista.')

    def mostra_lista(self, titulo: str, linhas: list) -> None:
        """Mostra todas as linhas numa janela só."""
        layout = [[sg.Text(titulo, font=('Helvetica', 15))],
                  [sg.Multiline('\n'.join(linhas), size=(90, 20), disabled=True)],
                  [sg.Button('Fechar')]]
        self.abre_janela(titulo, layout)

    def confirma(self, mensagem: str) -> bool:
        """Pergunta de sim ou não. Fechar no X conta como não."""
        layout = [[sg.Text(mensagem)],
                  [sg.Button('Sim'), sg.Button('Não')]]
        botao, _ = self.abre_janela('Confirmação', layout)
        return botao == 'Sim'

    def mostra_mensagem(self, msg) -> None:
        sg.popup(str(msg), title='Aviso')

    # ---------- Conversões: recebem o texto digitado e devolvem o valor, ou lançam ValueError

    def converte_texto(self, texto: str, campo: str) -> str:
        texto = texto.strip()
        if not texto:
            raise ValueError(f'O campo "{campo}" não pode ficar vazio.')
        return texto

    def converte_inteiro(self, texto: str, campo: str) -> int:
        try:
            return int(texto.strip())
        except ValueError:
            raise ValueError(f'O campo "{campo}" precisa ser um número inteiro.')

    def converte_valor(self, texto: str, campo: str) -> float:
        try:
            valor = float(texto.strip().replace(',', '.'))
        except ValueError:
            raise ValueError(f'O campo "{campo}" precisa ser um número.')
        if not math.isfinite(valor) or valor < 0:
            raise ValueError(f'O campo "{campo}" precisa ser maior ou igual a zero.')
        return valor

    def converte_data(self, texto: str, campo: str) -> date:
        try:
            return datetime.strptime(texto.strip(), '%d/%m/%Y').date()
        except ValueError:
            raise ValueError(f'O campo "{campo}" precisa estar no formato dd/mm/aaaa.')

    def converte_horario(self, texto: str, campo: str) -> time:
        try:
            return datetime.strptime(texto.strip(), '%H:%M').time()
        except ValueError:
            raise ValueError(f'O campo "{campo}" precisa estar no formato hh:mm.')

    def converte_CPF(self, texto: str, campo: str = 'CPF') -> str:
        cpf = texto.strip().replace('-', '').replace('.', '')
        if len(cpf) != 11 or not cpf.isdigit():
            raise ValueError(f'O campo "{campo}" precisa ter 11 dígitos.')
        return cpf

    # ---------- Leitura pelo terminal (T1): apagar quando todas as telas forem gráficas

    def le_num_inteiro(self, mensagem: str = "", ints_validos: list = None) -> int:
        while True:
            valor_lido = input(mensagem)
            try:
                valor_int = int(valor_lido)
                if ints_validos and valor_int not in ints_validos:
                    raise ValueError
                return valor_int
            except ValueError:
                print("Valor incorreto")
                if ints_validos:
                    print("Valores válidos:", ints_validos)

    def le_valor(self, mensagem: str = "") -> float:
        while True:
            valor_lido = input(mensagem).strip().replace(",", ".")
            try:
                valor = float(valor_lido)
                if not math.isfinite(valor) or valor < 0:
                    raise ValueError
                return valor
            except ValueError:
                print("Valor incorreto! Digite um número maior ou igual a zero.")

    def le_data(self, mensagem: str = "") -> date:
        while True:
            valor_lido = input(mensagem).strip()
            try:
                return datetime.strptime(valor_lido, "%d/%m/%Y").date()
            except ValueError:
                print("Data incorreta! Use o formato dd/mm/aaaa")

    def le_horario(self, mensagem: str = "") -> time:
        while True:
            valor_lido = input(mensagem).strip()
            try:
                return datetime.strptime(valor_lido, "%H:%M").time()
            except ValueError:
                print("Hora incorreta! Use o formato hh:mm")

    def le_texto(self, mensagem: str = "") -> str:
        while True:
            texto = input(mensagem).strip()
            if texto:
                return texto
            print("Este campo não pode ficar vazio")

    def le_CPF(self, mensagem: str = "") -> str:
        while True:
            texto = input(mensagem).strip().replace('-', '').replace('.', '')
            if len(texto) == 11 and texto.isdigit():
                return texto
            print('CPF inválido')