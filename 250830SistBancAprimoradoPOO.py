from datetime import datetime
from abc import ABC, abstractmethod

# -------------------------------
# HISTÓRICO DE TRANSAÇÕES
# -------------------------------
class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append(
            {
                "tipo": transacao.__class__.__name__,
                "valor": transacao.valor,
                "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            }
        )


# -------------------------------
# CLASSES DE TRANSAÇÃO
# -------------------------------
class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta):
        pass


class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        if conta.sacar(self._valor):
            conta.historico.adicionar_transacao(self)


class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        if conta.depositar(self._valor):
            conta.historico.adicionar_transacao(self)


# -------------------------------
# CLIENTE
# -------------------------------
class Cliente:
    def __init__(self, endereco):
        self._endereco = endereco
        self._contas = []

    @property
    def contas(self):
        return self._contas

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self._contas.append(conta)


class PessoaFisica(Cliente):
    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        self._nome = nome
        self._data_nascimento = data_nascimento
        self._cpf = cpf

    @property
    def nome(self):
        return self._nome

    @property
    def cpf(self):
        return self._cpf


# -------------------------------
# CONTA
# -------------------------------
class Conta:
    def __init__(self, numero: int, cliente: Cliente):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = "0001"   # fixado como valor padrão
        self._cliente = cliente
        self._historico = Historico()

    # -------- PROPRIEDADES --------
    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico

    # -------- FACTORY METHOD --------
    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    # -------- OPERAÇÕES --------
    def sacar(self, valor: float):
        if valor <= 0:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False

        if valor > self._saldo:
            print("\n@@@ Operação falhou! Saldo insuficiente. @@@")
            return False

        self._saldo -= valor
        print("\n=== Saque realizado com sucesso! ===")
        return True

    def depositar(self, valor: float):
        if valor <= 0:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False

        self._saldo += valor
        print("\n=== Depósito realizado com sucesso! ===")
        return True


# -------------------------------
# CONTA CORRENTE
# -------------------------------
class ContaCorrente(Conta):
    def __init__(self, numero: int, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self._limite = limite
        self._limite_saques = limite_saques

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    def sacar(self, valor: float):
        numero_saques = len(
            [t for t in self.historico.transacoes if t["tipo"] == Saque.__name__]
        )

        excedeu_limite = valor > self._limite
        excedeu_saques = numero_saques >= self._limite_saques

        if excedeu_limite:
            print("\n@@@ Operação falhou! O valor do saque excede o limite. @@@")
            return False

        if excedeu_saques:
            print("\n@@@ Operação falhou! Número máximo de saques excedido. @@@")
            return False

        return super().sacar(valor)


# -------------------------------
# FUNÇÕES AUXILIARES
# -------------------------------
def menu():
    opcoes = """
    ================ MENU ================
    [d]\tDepositar
    [s]\tSacar
    [e]\tExtrato
    [nc]\tNova conta
    [lc]\tListar contas
    [nu]\tNovo usuário
    [q]\tSair
    => """
    return input(opcoes)


def listar_contas(contas):
    for conta in contas:
        print(f"""
        Agência:\t{conta.agencia}
        Número:\t{conta.numero}
        Titular:\t{conta.cliente.nome}
        """)


def exibir_extrato(conta):
    print("\n=============== EXTRATO ===============")
    transacoes = conta.historico.transacoes

    if not transacoes:
        print("Não foram realizadas movimentações.")
    else:
        for t in transacoes:
            print(f"{t['tipo']}: R$ {t['valor']:.2f} em {t['data']}")

    print(f"\nSaldo:\tR$ {conta.saldo:.2f}")
    print("========================================")


# -------------------------------
# MAIN
# -------------------------------
def main():
    clientes = []
    contas = []
    numero_conta = 1

    while True:
        opcao = menu()

        if opcao == "nu":
            nome = input("Nome: ")
            data_nasc = input("Data de nascimento (dd/mm/aaaa): ")
            cpf = input("CPF: ")
            endereco = input("Endereço: ")

            cliente = PessoaFisica(nome, data_nasc, cpf, endereco)
            clientes.append(cliente)

            print("\n=== Usuário criado com sucesso! ===")

        elif opcao == "nc":
            cpf = input("Informe o CPF do cliente: ")
            cliente = next((c for c in clientes if c.cpf == cpf), None)

            if not cliente:
                print("\n@@@ Cliente não encontrado! Cadastre primeiro. @@@")
                continue

            tipo = input("Criar conta [c]orrente ou [s]imples? ")
            if tipo == "c":
                conta = ContaCorrente.nova_conta(cliente, numero_conta)
            else:
                conta = Conta.nova_conta(cliente, numero_conta)

            cliente.adicionar_conta(conta)
            contas.append(conta)
            numero_conta += 1

            print("\n=== Conta criada com sucesso! ===")

        elif opcao == "lc":
            listar_contas(contas)

        elif opcao == "d":
            cpf = input("CPF do cliente: ")
            cliente = next((c for c in clientes if c.cpf == cpf), None)

            if not cliente:
                print("\n@@@ Cliente não encontrado! @@@")
                continue

            valor = float(input("Valor do depósito: "))
            transacao = Deposito(valor)
            cliente.realizar_transacao(cliente.contas[0], transacao)

        elif opcao == "s":
            cpf = input("CPF do cliente: ")
            cliente = next((c for c in clientes if c.cpf == cpf), None)

            if not cliente:
                print("\n@@@ Cliente não encontrado! @@@")
                continue

            valor = float(input("Valor do saque: "))
            transacao = Saque(valor)
            cliente.realizar_transacao(cliente.contas[0], transacao)

        elif opcao == "e":
            cpf = input("CPF do cliente: ")
            cliente = next((c for c in clientes if c.cpf == cpf), None)

            if not cliente:
                print("\n@@@ Cliente não encontrado! @@@")
                continue

            exibir_extrato(cliente.contas[0])

        elif opcao == "q":
            print("\n=== Saindo do sistema ===")
            break

        else:
            print("\n@@@ Opção inválida! @@@")


if __name__ == "__main__":
    main()
