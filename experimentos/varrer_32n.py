"""Executa e retoma a coleta de 512 e 1.024 qubits até 32N."""

from experimentos.varrer_16n import main


MARCOS = (8, 16, 32)


if __name__ == "__main__":
    main(MARCOS)
