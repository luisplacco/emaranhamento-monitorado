"""Usa o mesmo sorteio e os mesmos observáveis do simulador Python."""

from array import array
import ctypes as c
from functools import lru_cache
from math import ceil
from pathlib import Path
import platform
import subprocess
import sys

from .circuito import Circuito
from .clifford import indices_das_saidas, mapas


SUFIXO = {"win32": ".dll", "darwin": ".dylib"}.get(sys.platform, ".so")
BIBLIOTECA = Path("work") / ("anel" + SUFIXO)
MAX_QUBITS = 2048


def compilar(destino=BIBLIOTECA):
    origem = Path(__file__).with_name("anel.c")
    destino = Path(destino).resolve()
    destino.parent.mkdir(parents=True, exist_ok=True)
    comando = [sys.executable, "-m", "ziglang", "cc", "-O3", "-march=native",
               "-Wall", "-Wextra", "-Werror", "-shared"]
    if sys.platform == "win32":
        cpu = {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "aarch64"}[platform.machine().lower()]
        comando += ["-target", cpu + "-windows-msvc", "-DANEL_SEM_CRT",
                    "-ffreestanding", "-nostdlib", "-fno-stack-protector"]
    elif sys.platform != "darwin":
        comando += ["-fPIC"]
    subprocess.run([*comando, str(origem), "-o", str(destino)], check=True)
    return destino


@lru_cache(maxsize=None)
def carregar(caminho, agrupado=False):
    dll = c.CDLL(str(caminho))
    try:
        entrada = dll.anel_avancar_agrupado if agrupado else dll.anel_avancar
    except AttributeError as erro:
        raise RuntimeError("Recompile a biblioteca com python -m monitorado.nativo.") from erro
    entrada.argtypes = [c.POINTER(c.c_uint64), c.c_uint, c.c_uint, c.c_uint,
                        c.c_char_p, c.POINTER(c.c_uint16), c.c_char_p]
    if agrupado:
        entrada.argtypes = [*entrada.argtypes, c.POINTER(c.c_uint64)]
    entrada.restype = c.c_uint32
    return entrada


@lru_cache(maxsize=None)
def carregar_gerador(caminho):
    entrada = getattr(c.CDLL(str(caminho)), "anel_avancar_gerado", None)
    if entrada is not None:
        p32 = c.POINTER(c.c_uint32)
        p64 = c.POINTER(c.c_uint64)
        entrada.argtypes = [p64, c.c_uint, c.c_uint, c.c_uint, c.c_char_p, p64,
                            p32, p32, c.c_uint64, p32]
        entrada.restype = c.c_uint32
    return entrada


@lru_cache(maxsize=1)
def mapa_de_bytes():
    return bytes(mascara for mapa, _ in mapas() for mascara in indices_das_saidas(mapa))


class EvolucaoNativa:
    def __init__(self, n, semente, biblioteca=BIBLIOTECA):
        if not 4 <= n <= MAX_QUBITS or n % 4:
            raise ValueError(f"Use de 4 a {MAX_QUBITS} qubits, em múltiplos de quatro.")
        if sys.byteorder != "little":
            raise ValueError("O motor compilado usa a ordem de bytes little-endian.")
        agrupado = n > 512
        caminho = Path(biblioteca).resolve()
        self._gerar = carregar_gerador(caminho) if n >= 1024 else None
        if n > 1024 and self._gerar is None:
            raise RuntimeError("Recompile a biblioteca com python -m monitorado.nativo.")
        self._avancar = carregar(caminho, agrupado)
        self._circuito = Circuito(n, semente)
        self._palavras = (n + 63) // 64
        grupos = (2 * n + 15) // 16
        self._suportes = ((c.c_uint64 * (grupos * self._palavras))(),) if agrupado else ()
        if self._gerar is not None:
            portas, medidas = self._circuito.portas, self._circuito.medidas
            self._estados_rng = tuple((c.c_uint32 * 625)(*r.getstate()[1]) for r in (portas, medidas))
        self._colunas = array("Q", [0]) * (2 * n * self._palavras)
        self._ponteiro = (c.c_uint64 * len(self._colunas)).from_buffer(self._colunas)
        for q in range(n):
            self._colunas[(2 * q + 1) * self._palavras + q // 64] = 1 << (q % 64)

    @property
    def totais(self):
        return self._circuito.total_medidas, self._circuito.total_aleatorias

    def avancar(self, camadas, p_ppm):
        anel = self._circuito
        if not 1 <= camadas or not 0 <= p_ppm <= 1_000_000:
            raise ValueError("Informe camadas positivas e uma taxa entre zero e um milhão.")
        if anel.n * camadas > 2 ** 32 - 1 or anel.rodada + camadas > 2 ** 32 - 1:
            raise ValueError("O bloco ultrapassa a capacidade de contagem do motor.")
        if self._gerar is not None:
            # random.Random usa uma grade binária de 53 bits no intervalo [0, 1).
            limiar = ceil((p_ppm / 1_000_000) * (1 << 53))
            medidas_aplicadas = c.c_uint32()
            aleatorias = self._gerar(self._ponteiro, anel.n, anel.rodada, camadas,
                                     mapa_de_bytes(), *self._suportes, *self._estados_rng,
                                     limiar, c.byref(medidas_aplicadas))
            anel.rodada += camadas
            anel.total_medidas += medidas_aplicadas.value
            anel.total_aleatorias += aleatorias
            return
        sortear_porta = anel.portas.randrange
        portas = array("H", (sortear_porta(720) for _ in range(camadas * anel.n // 2)))
        if p_ppm == 0:
            medidas = bytes(camadas * anel.n)
        else:
            random = anel.medidas.random
            p = p_ppm / 1_000_000
            medidas = bytes(random() < p for _ in range(camadas * anel.n))
        vetor = (c.c_uint16 * len(portas)).from_buffer(portas)
        aleatorias = self._avancar(self._ponteiro, anel.n, anel.rodada, camadas,
                                   mapa_de_bytes(), vetor, medidas, *self._suportes)
        anel.rodada += camadas
        anel.total_medidas += medidas.count(1)
        anel.total_aleatorias += aleatorias

    def colunas(self):
        dados = self._colunas.tobytes()
        largura = self._palavras * 8
        return [int.from_bytes(dados[i:i + largura], "little") for i in range(0, len(dados), largura)]

    def metricas(self):
        colunas = self.colunas()
        self._circuito.tabela.x[:] = colunas[::2]
        self._circuito.tabela.z[:] = colunas[1::2]
        return self._circuito.metricas()


if __name__ == "__main__":
    print(compilar())
