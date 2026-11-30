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
        largura = max(28, max(len(texto) for texto in opcoes.values()) + 4)   # cabe o texto mais longo
        layout = [[sg.Text(titulo, font=('Helvetica', 15))]]
        for numero, texto in opcoes.items():
            layout.append([sg.Button(texto, key=numero, size=(largura, 1))])
        botao, _ = self.abre_janela(titulo, layout)
        if botao is None:
            return 0
        return botao

    def formulario(self, titulo: str, campos: list, converte, iniciais: dict = None,
                   buscas: dict = None) -> dict | None:
        """Formulário com um campo de texto por item de campos: [(chave, rótulo), ...].
        converte recebe os textos digitados e devolve o dicionário pronto, ou lança ValueError.
        Se der erro, mostra a mensagem e reabre a janela com o que já foi digitado.
        iniciais (opcional) preenche os campos, por exemplo com os dados atuais num alterar.
        buscas (opcional) põe um botão Buscar ao lado dos campos indicados: {chave: {código: nome}}.
        O botão abre a lista desses cadastros e preenche o campo com o código escolhido.
        Devolve None se o usuário cancelar ou fechar no X."""
        valores = dict(iniciais) if iniciais else {}
        buscas = buscas or {}
        rotulos = dict(campos)
        while True:
            layout = [[sg.Text(titulo, font=('Helvetica', 15))]]
            for chave, rotulo in campos:
                linha = [sg.Text(rotulo, size=(30, 1)),
                         sg.InputText(valores.get(chave, ''), key=chave, size=(30, 1))]
                if chave in buscas:
                    linha.append(sg.Button('Buscar', key=('buscar', chave)))
                layout.append(linha)
            layout.append([sg.Button('Confirmar'), sg.Button('Cancelar')])

            botao, valores = self.abre_janela(titulo, layout)
            if isinstance(botao, tuple) and botao[0] == 'buscar':
                chave = botao[1]
                escolhido = self.__busca(rotulos[chave], buscas[chave])
                if escolhido is not None:
                    valores[chave] = escolhido
                continue
            if botao != 'Confirmar':
                return None
            try:
                return converte(valores)
            except ValueError as erro:
                self.mostra_mensagem(erro)

    def __busca(self, rotulo: str, cadastrados: dict) -> str | None:
        """Lista os cadastros ({código: nome}) para o botão Buscar. Devolve o código escolhido ou None."""
        if not cadastrados:
            self.mostra_mensagem(f'Não há nada cadastrado para "{rotulo}".')
            return None
        opcoes = {codigo: f'{codigo} - {nome}' for codigo, nome in cadastrados.items()}
        return self.seleciona(f'Buscar: {rotulo}', opcoes)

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