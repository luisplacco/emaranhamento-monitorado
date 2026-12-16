"""Executa e retoma a coleta de 1.024 e 2.048 qubits até 64N."""

from experimentos.varrer_16n import main

MARCOS = (16, 32, 64)


if __name__ == "__main__":
    main(MARCOS)
