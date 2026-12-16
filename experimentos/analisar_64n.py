"""Confere os prefixos de 32N e analisa as três leituras até 64N."""

from experimentos.analisar_32n import main
from experimentos.varrer_32n import MARCOS as MARCOS_32N
from experimentos.varrer_64n import MARCOS


if __name__ == "__main__":
    main(MARCOS, MARCOS_32N)
