/* Evolução binária de um anel Clifford. O chamador fornece todos os sorteios. */
#include <stdint.h>

#ifdef _WIN32
#define EXPORTAR __declspec(dllexport)
#else
#define EXPORTAR __attribute__((visibility("default")))
#endif

#if defined(_WIN32) && defined(ANEL_SEM_CRT)
/* Entrada PE mínima para a DLL, que não usa o runtime C do Windows. */
int __stdcall _DllMainCRTStartup(void *modulo, unsigned motivo, void *reservado) {
    (void)modulo;
    (void)motivo;
    (void)reservado;
    return 1;
}
#endif

#define INLINE __attribute__((always_inline)) static inline
#define COLUNAS_POR_GRUPO 16

typedef uint64_t quatro_palavras __attribute__((vector_size(32), aligned(8), may_alias));

INLINE void porta_16(uint64_t *xa, uint64_t *xb, uint64_t *za, uint64_t *zb,
                     const uint8_t *mapa) {
    quatro_palavras *a = (quatro_palavras *)xa, *b = (quatro_palavras *)xb;
    quatro_palavras *c = (quatro_palavras *)za, *d = (quatro_palavras *)zb;
    for (unsigned j = 0; j < 4; ++j) {
        quatro_palavras av = a[j], bv = b[j], cv = c[j], dv = d[j];
        quatro_palavras ab = av ^ bv, cd = cv ^ dv;
        quatro_palavras somas[16] = {
            {0, 0, 0, 0}, av, bv, ab, cv, av ^ cv, bv ^ cv, ab ^ cv,
            dv, av ^ dv, bv ^ dv, ab ^ dv, cd, av ^ cd, bv ^ cd, ab ^ cd
        };
        a[j] = somas[mapa[0]];
        b[j] = somas[mapa[1]];
        c[j] = somas[mapa[2]];
        d[j] = somas[mapa[3]];
    }
}

INLINE void porta(uint64_t *xa, uint64_t *xb, uint64_t *za, uint64_t *zb,
                  const uint8_t *mapa, unsigned palavras) {
    for (unsigned j = 0; j < palavras; ++j) {
        uint64_t a = xa[j], b = xb[j], c = za[j], d = zb[j];
        uint64_t ab = a ^ b, cd = c ^ d;
        uint64_t somas[16] = {
            0, a, b, ab, c, a ^ c, b ^ c, ab ^ c,
            d, a ^ d, b ^ d, ab ^ d, cd, a ^ cd, b ^ cd, ab ^ cd
        };
        xa[j] = somas[mapa[0]];
        xb[j] = somas[mapa[1]];
        za[j] = somas[mapa[2]];
        zb[j] = somas[mapa[3]];
    }
}

INLINE void xor_coluna(uint64_t *coluna, const uint64_t *anti, unsigned palavras) {
    for (unsigned j = 0; j < palavras; ++j) {
        coluna[j] ^= anti[j];
    }
}

INLINE unsigned medir(uint64_t *tabela, unsigned n, unsigned q, unsigned palavras,
                      uint64_t *suportes) {
    const uint64_t *xq = tabela + 2 * q * palavras;
    unsigned bloco = 0;
    while (bloco < palavras && xq[bloco] == 0) {
        ++bloco;
    }
    if (bloco == palavras) {
        return 0;
    }

    uint64_t anti[16];
    for (unsigned j = 0; j < palavras; ++j) {
        anti[j] = xq[j];
    }
    uint64_t pivo = anti[bloco] & (0 - anti[bloco]);
    if (suportes) {
        for (unsigned inicio = 0; inicio < 2 * n; inicio += COLUNAS_POR_GRUPO) {
            uint64_t *grupo = suportes + inicio / COLUNAS_POR_GRUPO * palavras;
            if (!(grupo[bloco] & pivo)) {
                continue;
            }
            unsigned fim = inicio + COLUNAS_POR_GRUPO;
            if (fim > 2 * n) {
                fim = 2 * n;
            }
            unsigned alteradas = 0;
            for (unsigned c = inicio; c < fim; ++c) {
                uint64_t *coluna = tabela + c * palavras;
                if (coluna[bloco] & pivo) {
                    xor_coluna(coluna, anti, palavras);
                    ++alteradas;
                }
            }
            if (alteradas) {
                for (unsigned j = 0; j < palavras; ++j) {
                    grupo[j] |= anti[j];
                }
            }
            /* O XOR retira o bit do pivô de todas as colunas do grupo. */
            grupo[bloco] &= ~pivo;
        }
        suportes[(2 * q + 1) / COLUNAS_POR_GRUPO * palavras + bloco] |= pivo;
    } else {
        for (unsigned c = 0; c < 2 * n; ++c) {
            uint64_t *coluna = tabela + c * palavras;
            if (coluna[bloco] & pivo) {
                xor_coluna(coluna, anti, palavras);
            }
        }
    }
    tabela[(2 * q + 1) * palavras + bloco] |= pivo;
    return 1;
}

INLINE uint32_t avancar(uint64_t *tabela, unsigned n, unsigned palavras,
                        unsigned rodada, unsigned camadas, const uint8_t *mapas,
                        const uint16_t *portas, const uint8_t *medidas, uint64_t *suportes) {
    if (suportes) {
        unsigned grupos = (2 * n + COLUNAS_POR_GRUPO - 1) / COLUNAS_POR_GRUPO;
        for (unsigned j = 0; j < grupos * palavras; ++j) {
            suportes[j] = 0;
        }
        for (unsigned c = 0; c < 2 * n; ++c) {
            uint64_t *grupo = suportes + c / COLUNAS_POR_GRUPO * palavras;
            for (unsigned j = 0; j < palavras; ++j) {
                grupo[j] |= tabela[c * palavras + j];
            }
        }
    }
    uint32_t aleatorias = 0;
    for (unsigned t = 0; t < camadas; ++t) {
        unsigned inicio = (rodada + t) & 1;
        for (unsigned a = inicio; a < n; a += 2) {
            unsigned b = a + 1 == n ? 0 : a + 1;
            uint64_t *x_a = tabela + 2 * a * palavras;
            uint64_t *x_b = tabela + 2 * b * palavras;
            uint64_t *z_a = x_a + palavras, *z_b = x_b + palavras;
            const uint8_t *mapa = mapas + 4 * *portas++;
            if (palavras == 16) {
                porta_16(x_a, x_b, z_a, z_b, mapa);
            } else {
                porta(x_a, x_b, z_a, z_b, mapa, palavras);
            }
            if (suportes) {
                uint64_t *ga = suportes + (2 * a) / COLUNAS_POR_GRUPO * palavras;
                uint64_t *gb = suportes + (2 * b) / COLUNAS_POR_GRUPO * palavras;
                if (ga == gb) {
                    for (unsigned j = 0; j < palavras; ++j) {
                        ga[j] |= x_a[j] | x_b[j] | z_a[j] | z_b[j];
                    }
                } else {
                    for (unsigned j = 0; j < palavras; ++j) {
                        ga[j] |= x_a[j] | z_a[j];
                        gb[j] |= x_b[j] | z_b[j];
                    }
                }
            }
        }
        for (unsigned q = 0; q < n; ++q) {
            if (*medidas++) {
                aleatorias += medir(tabela, n, q, palavras, suportes);
            }
        }
    }
    return aleatorias;
}

EXPORTAR uint32_t anel_avancar(uint64_t *tabela, unsigned n, unsigned rodada,
                              unsigned camadas, const uint8_t *mapas,
                              const uint16_t *portas, const uint8_t *medidas) {
    /* O compilador desenrola os blocos correspondentes ao plano de 16N. */
    unsigned palavras = (n + 63) / 64;
    switch (palavras) {
    case 1: return avancar(tabela, n, 1, rodada, camadas, mapas, portas, medidas, 0);
    case 2: return avancar(tabela, n, 2, rodada, camadas, mapas, portas, medidas, 0);
    case 4: return avancar(tabela, n, 4, rodada, camadas, mapas, portas, medidas, 0);
    case 8: return avancar(tabela, n, 8, rodada, camadas, mapas, portas, medidas, 0);
    default: return avancar(tabela, n, palavras, rodada, camadas, mapas, portas, medidas, 0);
    }
}

EXPORTAR uint32_t anel_avancar_agrupado(uint64_t *tabela, unsigned n, unsigned rodada,
                                       unsigned camadas, const uint8_t *mapas,
                                       const uint16_t *portas, const uint8_t *medidas,
                                       uint64_t *suportes) {
    unsigned palavras = (n + 63) / 64;
    if (palavras == 16) {
        return avancar(tabela, n, 16, rodada, camadas, mapas, portas, medidas, suportes);
    }
    return avancar(tabela, n, palavras, rodada, camadas, mapas, portas, medidas, suportes);
}
