from __future__ import annotations
from typing import TYPE_CHECKING
from limite.tela_clinica import TelaClinica
from entidade.clinica import Clinica
from exceptions.clinica_repetida_exception import ClinicaRepetidaException
from exceptions.clinica_inexistente_exception import ClinicaInexistenteException
from exceptions.profissional_inexistente_exception import ProfissionalInexistenteException
from exceptions.profissional_nao_vinculado_exception import ProfissionalNaoVinculadoException
from dao.dao_clinica import ClinicaDAO

if TYPE_CHECKING:
    from controle.controlador_sistema import ControladorSistema
    from controle.controlador_profissionais import ControladorProfissionais

class ControladorClinicas:
    def __init__(self, controlador_sistema: ControladorSistema, controlador_profissionais: ControladorProfissionais) -> None:
        self.__controlador_sistema = controlador_sistema
        self.__controlador_profissionais = controlador_profissionais
        self.__tela_clinica = TelaClinica()
        self.__clinica_dao = ClinicaDAO()

    def pega_clinica_por_codigo(self, codigo: str) -> Clinica | None:
        return self.__clinica_dao.get(codigo)

    def pega_clinicas(self) -> list:
        return list(self.__clinica_dao.get_all())
    
    def __dados_da_clinica(self, clinica: Clinica) -> dict:
        return {'codigo': clinica.codigo,
                'nome': clinica.nome,
                'localizacao': clinica.localizacao,
                'descricao': clinica.descricao,
                'horario_abertura': clinica.horario_abertura.strftime('%H:%M'),
                'horario_fechamento': clinica.horario_fechamento.strftime('%H:%M'),
                'profissionais': [f'{p.nome} ({p.cpf})' for p in clinica.profissionais]}

    def __seleciona_clinica(self) -> Clinica | None:
        clinicas = list(self.__clinica_dao.get_all())
        if not clinicas:
            self.__tela_clinica.mostra_mensagem('Nenhuma clínica cadastrada')
            return None

        codigo = self.__tela_clinica.seleciona_clinica([self.__dados_da_clinica(c) for c in clinicas])
        if codigo is None:
            return None
        return self.pega_clinica_por_codigo(codigo)

    def incluir_clinica(self) -> None:
        dados = self.__tela_clinica.pega_dados_clinica()
        if dados is None:
            return
        try:
            if self.pega_clinica_por_codigo(dados['codigo']) is not None:
                raise ClinicaRepetidaException(dados['codigo'])
            clinica = Clinica(dados['codigo'], dados['nome'],
                                  dados['localizacao'], dados['descricao'],
                                  dados['horario_abertura'], dados['horario_fechamento'])
            self.__clinica_dao.add(clinica)
            self.__tela_clinica.mostra_mensagem('Clínica incluída com sucesso!')
        
        except (ClinicaRepetidaException, TypeError, ValueError) as e:
            self.__tela_clinica.mostra_mensagem(e)

    def alterar_clinica(self) -> None:
        clinica = self.__seleciona_clinica()
        if clinica is None:
            return

        codigo_antigo = clinica.codigo
        dados = self.__tela_clinica.pega_dados_clinica(self.__dados_da_clinica(clinica))
        if dados is None:
            return

        novo_codigo = dados['codigo']
        abertura = dados['horario_abertura']
        fechamento = dados['horario_fechamento']
        try:
            if novo_codigo != codigo_antigo and self.pega_clinica_por_codigo(novo_codigo) is not None:
                raise ClinicaRepetidaException(novo_codigo)

            clinica.codigo = novo_codigo
            clinica.nome = dados['nome']
            clinica.localizacao = dados['localizacao']
            clinica.descricao = dados['descricao']

            if abertura >= clinica.horario_fechamento:
                clinica.horario_fechamento = fechamento
                clinica.horario_abertura = abertura
            else:
                clinica.horario_abertura = abertura
                clinica.horario_fechamento = fechamento

            if novo_codigo != codigo_antigo:
                self.__clinica_dao.remove(codigo_antigo)
            self.__clinica_dao.add(clinica)
            self.__tela_clinica.mostra_mensagem('Clínica alterada com sucesso!')

        except (ClinicaRepetidaException, TypeError, ValueError) as e:
            self.__tela_clinica.mostra_mensagem(e)

    def lista_clinicas(self) -> None:
        clinicas = self.__clinica_dao.get_all()
        if not clinicas:
            self.__tela_clinica.mostra_mensagem('Nenhuma clínica cadastrada')
            return
        self.__tela_clinica.mostra_clinicas([self.__dados_da_clinica(c) for c in clinicas])

    def excluir_clinica(self) -> None:
        clinica = self.__seleciona_clinica()
        if clinica is None:
            return

        if self.__tela_clinica.confirma(f'Excluir a clínica {clinica.nome} com código {clinica.codigo}?\n'
                                        f'Os profissionais vinculados a essa clínica não serão excluídos.'):
            self.__clinica_dao.remove(clinica.codigo)
            self.__tela_clinica.mostra_mensagem('Clínica removida com sucesso!')

    def vincular_profissional(self) -> None:
        clinica = self.__seleciona_clinica()
        if clinica is None:
            return

        vinculados = [p.cpf for p in clinica.profissionais]
        disponiveis = {p.cpf: p for p in self.__controlador_profissionais.pega_profissionais() if p.cpf not in vinculados}
        if not disponiveis:
            self.__tela_clinica.mostra_mensagem('Não há profissionais disponíveis para vincular')
            return

        opcoes = {cpf: f'Nome: {p.nome} | CPF: {cpf}' for cpf, p in disponiveis.items()}
        cpf = self.__tela_clinica.seleciona_profissional(opcoes)
        if cpf is None:
            return

        clinica.incluir_profissional(disponiveis[cpf])
        self.__clinica_dao.add(clinica)
        self.__tela_clinica.mostra_mensagem('Profissional vinculado com sucesso!')

    def desvincular_profissional(self) -> None:
            clinica = self.__seleciona_clinica()
            if clinica is None:
                return

            if not clinica.profissionais:
                self.__tela_clinica.mostra_mensagem('Nenhum profissional vinculado')
                return

            opcoes = {p.cpf: f'{p.nome} - CPF {p.cpf}' for p in clinica.profissionais}
            cpf = self.__tela_clinica.seleciona_profissional(opcoes)
            if cpf is None:
                return

            profissional = next(p for p in clinica.profissionais if p.cpf == cpf)
            if self.__tela_clinica.confirma(f'Desvincular o profissional {profissional.nome} com CPF {profissional.cpf}?'):
                clinica.excluir_profissional(profissional)
                self.__clinica_dao.add(clinica)
                self.__tela_clinica.mostra_mensagem('Profissional desvinculado com sucesso!')

    def desvincular_profissional_de_todas(self, cpf: str) -> None:
        for clinica in list(self.__clinica_dao.get_all()):
            if clinica.desvincular_profissional_por_cpf(cpf):
                self.__clinica_dao.add(clinica)    

    def retornar(self) -> None:
        self.__controlador_sistema.abre_tela()

    def abre_tela(self) -> None:
        lista_opcoes = {1: self.incluir_clinica, 2: self.alterar_clinica, 3: self.lista_clinicas, 4: self.excluir_clinica, 5: self.vincular_profissional, 6: self.desvincular_profissional,  0: self.retornar}

        continua = True
        while continua:
            lista_opcoes[self.__tela_clinica.tela_opcoes()]()
    
