from __future__ import annotations
from typing import TYPE_CHECKING
from exceptions.acompanhante_menor_de_idade_exception import AcompanhanteMenorDeIdadeException
from exceptions.horario_fora_do_funcionamento_exception import HorarioForaDoFuncionamentoException
from exceptions.paciente_menor_de_idade_exception import PacienteMenorDeIdadeException
from exceptions.profissional_nao_vinculado_exception import ProfissionalNaoVinculadoException
from limite.tela_atendimento import TelaAtendimento
from entidade.atendimento import Atendimento
from exceptions.atendimento_repetido_exception import AtendimentoRepetidoException
from exceptions.atendimento_inexistente_exception import AtendimentoInexistenteException
from exceptions.paciente_inexistente_exception import PacienteInexistenteException
from exceptions.profissional_inexistente_exception import ProfissionalInexistenteException
from exceptions.clinica_inexistente_exception import ClinicaInexistenteException
from exceptions.tipo_atendimento_inexistente_exception import TipoAtendimentoInexistenteException

if TYPE_CHECKING:
    from controle.controlador_sistema import ControladorSistema

class ControladorAtendimentos:

    def __init__(self, controlador_sistema: ControladorSistema) -> None:
        self.__controlador_sistema = controlador_sistema
        self.__atendimentos = []
        self.__tela_atendimento = TelaAtendimento()
        self.__continua = True

    @property
    def atendimentos(self) -> list:
        return self.__atendimentos

    def pega_atendimento_por_codigo(self, codigo: str) -> Atendimento | None:
        for atendimento in self.__atendimentos:
            if atendimento.codigo == codigo:
                return atendimento
        return None

    # ---------- métodos auxiliares (privados), usados no incluir e no alterar

    def __busca_cadastros(self, dados: dict) -> tuple:
        sistema = self.__controlador_sistema

        paciente = sistema.controlador_pacientes().pega_paciente_por_cpf(dados["cpf_paciente"])
        if paciente is None:
            raise PacienteInexistenteException(dados["cpf_paciente"])

        profissional = sistema.controlador_profissionais().pega_profissional_por_cpf(dados["cpf_profissional"])
        if profissional is None:
            raise ProfissionalInexistenteException(dados["cpf_profissional"])

        clinica = sistema.controlador_clinica().pega_clinica_por_codigo(dados["codigo_clinica"])
        if clinica is None:
            raise ClinicaInexistenteException(dados["codigo_clinica"])

        tipo_atendimento = sistema.controlador_tipos_atendimento().pega_tipo_atendimento_por_codigo(
            dados["codigo_tipo_atendimento"])
        if tipo_atendimento is None:
            raise TipoAtendimentoInexistenteException(dados["codigo_tipo_atendimento"])

        return paciente, profissional, clinica, tipo_atendimento

    def __verifica_regras_da_clinica(self, atendimento: Atendimento) -> None:
        profissional = atendimento.profissional
        clinica = atendimento.clinica
        if profissional not in clinica.profissionais:
            raise ProfissionalNaoVinculadoException(profissional.nome, clinica.nome)
        if not clinica.esta_aberta(atendimento):
            raise HorarioForaDoFuncionamentoException(clinica.nome)

    def __verifica_acompanhante(self, atendimento: Atendimento) -> None:
        paciente = atendimento.paciente
        if paciente.maior_de_idade(atendimento.data) or atendimento.acompanhante is not None:
            return
        if not self.__tela_atendimento.pergunta_acompanhante(paciente.nome):
            raise PacienteMenorDeIdadeException(paciente.nome)
        dados = self.__tela_atendimento.pega_dados_acompanhante()
        atendimento.incluir_acompanhante(dados["nome"], dados["celular"],
                                         dados["cpf"], dados["data_nascimento"])

    def __verifica_conflito_de_horario(self, novo: Atendimento) -> None:
        for existente in self.__atendimentos:
            if existente.codigo == novo.codigo or existente.data != novo.data:
                continue
            se_sobrepoem = novo.horario_inicio < existente.horario_fim and existente.horario_inicio < novo.horario_fim
            if not se_sobrepoem:
                continue
            if existente.profissional is novo.profissional:
                raise ValueError(f"O profissional {novo.profissional.nome} já tem o atendimento "
                                 f"{existente.codigo} nesse horário.")
            if existente.paciente is novo.paciente:
                raise ValueError(f"O paciente {novo.paciente.nome} já tem o atendimento "
                                 f"{existente.codigo} nesse horário.")

    def incluir_atendimento(self) -> None:
        dados = self.__tela_atendimento.pega_dados_atendimento()
        try:
            if self.pega_atendimento_por_codigo(dados["codigo"]) is not None:
                raise AtendimentoRepetidoException(dados["codigo"])

            paciente, profissional, clinica, tipo_atendimento = self.__busca_cadastros(dados)
            atendimento = Atendimento(dados["codigo"], clinica, paciente, profissional,
                                      tipo_atendimento, dados["data"], dados["horario_inicio"],
                                      dados["horario_fim"], dados["valor"])
            self.__verifica_regras_da_clinica(atendimento)
            self.__verifica_conflito_de_horario(atendimento)
            self.__verifica_acompanhante(atendimento)

            self.__atendimentos.append(atendimento)
            self.__tela_atendimento.mostra_mensagem("Atendimento incluído com sucesso.")


        except (AtendimentoRepetidoException, PacienteInexistenteException,
                ProfissionalInexistenteException, ClinicaInexistenteException,
                TipoAtendimentoInexistenteException,  ProfissionalNaoVinculadoException, HorarioForaDoFuncionamentoException,
                PacienteMenorDeIdadeException, AcompanhanteMenorDeIdadeException,
                TypeError, ValueError) as e:
            self.__tela_atendimento.mostra_mensagem(e)

    def alterar_atendimento(self) -> None:
        if not self.__atendimentos:
            self.__tela_atendimento.mostra_mensagem("Nenhum atendimento cadastrado.")
            return
        self.lista_atendimentos()
        codigo = self.__tela_atendimento.seleciona_atendimento()
        try:
            atendimento = self.pega_atendimento_por_codigo(codigo)
            if atendimento is None:
                raise AtendimentoInexistenteException(codigo)

            dados = self.__tela_atendimento.pega_dados_atendimento()
            paciente, profissional, clinica, tipo_atendimento = self.__busca_cadastros(dados)

            if dados["valor"] + atendimento.valor_procedimentos() < atendimento.valor_pago():
                raise ValueError("Com esse valor, o total do atendimento ficaria menor que o valor já pago.")
            provisorio = Atendimento(atendimento.codigo, clinica, paciente, profissional,
                                     tipo_atendimento, dados["data"], dados["horario_inicio"],
                                     dados["horario_fim"], dados["valor"])
            self.__verifica_regras_da_clinica(provisorio)
            self.__verifica_conflito_de_horario(provisorio)
            if atendimento.acompanhante is None:
                self.__verifica_acompanhante(provisorio)

            atendimento.clinica = clinica
            atendimento.paciente = paciente
            atendimento.profissional = profissional
            atendimento.tipo_atendimento = tipo_atendimento
            atendimento.data = dados["data"]
            atendimento.horario_inicio = dados["horario_inicio"]
            atendimento.horario_fim = dados["horario_fim"]
            atendimento.valor = dados["valor"]
            if provisorio.acompanhante is not None:
                acompanhante = provisorio.acompanhante
                atendimento.incluir_acompanhante(acompanhante.nome, acompanhante.celular,
                                                 acompanhante.cpf, acompanhante.data_nascimento)
            self.__tela_atendimento.mostra_mensagem("Atendimento alterado com sucesso.")

        except (AtendimentoInexistenteException, PacienteInexistenteException,
                    ProfissionalInexistenteException, ClinicaInexistenteException,
                    TipoAtendimentoInexistenteException,
                    ProfissionalNaoVinculadoException, HorarioForaDoFuncionamentoException,
                    PacienteMenorDeIdadeException, AcompanhanteMenorDeIdadeException,
                    TypeError, ValueError) as e:
            self.__tela_atendimento.mostra_mensagem(e)

    def lista_atendimentos(self) -> None:
        if not self.__atendimentos:
            self.__tela_atendimento.mostra_mensagem("Nenhum atendimento cadastrado.")
            return
        for atendimento in self.__atendimentos:
            if atendimento.acompanhante is not None:
                acompanhante = atendimento.acompanhante.nome
            else:
                acompanhante = "Nenhum"
            self.__tela_atendimento.mostra_atendimento({
                "codigo": atendimento.codigo,
                "paciente": atendimento.paciente.nome,
                "acompanhante": acompanhante,
                "profissional": atendimento.profissional.nome,
                "clinica": atendimento.clinica.nome,
                "tipo_atendimento": atendimento.tipo_atendimento.nome,
                "data": atendimento.data,
                "horario_inicio": atendimento.horario_inicio,
                "horario_fim": atendimento.horario_fim,
                "valor": atendimento.valor,
                "valor_procedimentos": atendimento.valor_procedimentos(),
                "valor_total": atendimento.valor_total(),
                "valor_pago": atendimento.valor_pago(),
                "valor_restante": atendimento.valor_restante()})

    def excluir_atendimento(self) -> None:
        if not self.__atendimentos:
            self.__tela_atendimento.mostra_mensagem("Nenhum atendimento cadastrado.")
            return
        self.lista_atendimentos()
        codigo = self.__tela_atendimento.seleciona_atendimento()
        try:
            atendimento = self.pega_atendimento_por_codigo(codigo)
            if atendimento is None:
                raise AtendimentoInexistenteException(codigo)
            self.__atendimentos.remove(atendimento)
            self.__tela_atendimento.mostra_mensagem("Atendimento excluído.")
        except AtendimentoInexistenteException as e:
            self.__tela_atendimento.mostra_mensagem(e)

    def retornar(self) -> None:
        self.__continua = False

    def abre_tela(self) -> None:
        lista_opcoes = {1: self.incluir_atendimento, 2: self.alterar_atendimento,
                        3: self.lista_atendimentos, 4: self.excluir_atendimento,
                        0: self.retornar}
        self.__continua = True
        while self.__continua:
            lista_opcoes[self.__tela_atendimento.tela_opcoes()]()