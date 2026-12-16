/* Evolução binária de um anel Clifford. O chamador fornece todos os sorteios. */
#include <stdint.h>
#include "sorteios.h"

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

INLINE quatro_palavras combinar(quatro_palavras a, quatro_palavras b,
                                quatro_palavras c, quatro_palavras d, unsigned mascara) {
    return (a & (uint64_t)(0ULL - (mascara & 1U)))
         ^ (b & (uint64_t)(0ULL - ((mascara >> 1) & 1U)))
         ^ (c & (uint64_t)(0ULL - ((mascara >> 2) & 1U)))
         ^ (d & (uint64_t)(0ULL - ((mascara >> 3) & 1U)));
}

INLINE void porta_vetorial(uint64_t *xa, uint64_t *xb, uint64_t *za, uint64_t *zb,
                           const uint8_t *mapa, unsigned palavras) {
    quatro_palavras *a = (quatro_palavras *)xa, *b = (quatro_palavras *)xb;
    quatro_palavras *c = (quatro_palavras *)za, *d = (quatro_palavras *)zb;
    for (unsigned j = 0; j < palavras / 4; ++j) {
        quatro_palavras av = a[j], bv = b[j], cv = c[j], dv = d[j];
        a[j] = combinar(av, bv, cv, dv, mapa[0]);
        b[j] = combinar(av, bv, cv, dv, mapa[1]);
        c[j] = combinar(av, bv, cv, dv, mapa[2]);
        d[j] = combinar(av, bv, cv, dv, mapa[3]);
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
                      uint64_t *suportes, unsigned grupos) {
    const uint64_t *xq = tabela + 2 * q * palavras;
    unsigned bloco = 0;
    while (bloco < palavras && xq[bloco] == 0) {
        ++bloco;
    }
    if (bloco == palavras) {
        return 0;
    }

    uint64_t anti[32];
    for (unsigned j = 0; j < palavras; ++j) {
        anti[j] = xq[j];
    }
    uint64_t pivo = anti[bloco] & (0 - anti[bloco]);
    if (suportes) {
        uint64_t *plano_pivo = suportes + bloco * grupos;
        for (unsigned g = 0; g < grupos; ++g) {
            if (g % 4 == 0 && g + 4 <= grupos) {
                const quatro_palavras bloco_grupos = *(const quatro_palavras *)(plano_pivo + g);
                if (!((bloco_grupos[0] | bloco_grupos[1] | bloco_grupos[2] | bloco_grupos[3]) & pivo)) {
                    g += 3;
                    continue;
                }
            }
            if (!(plano_pivo[g] & pivo)) {
                continue;
            }
            unsigned inicio = g * COLUNAS_POR_GRUPO;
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
                    if (anti[j]) {
                        suportes[j * grupos + g] |= anti[j];
                    }
                }
            }
            /* O XOR retira o bit do pivô de todas as colunas do grupo. */
            plano_pivo[g] &= ~pivo;
        }
        plano_pivo[(2 * q + 1) / COLUNAS_POR_GRUPO] |= pivo;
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
                        const uint16_t *portas, const uint8_t *medidas, uint64_t *suportes,
                        uint32_t *rng_portas, uint32_t *rng_medidas, uint64_t limiar,
                        uint32_t *total_medidas) {
    unsigned grupos = (2 * n + COLUNAS_POR_GRUPO - 1) / COLUNAS_POR_GRUPO;
    if (suportes) {
        for (unsigned j = 0; j < grupos * palavras; ++j) {
            suportes[j] = 0;
        }
        for (unsigned c = 0; c < 2 * n; ++c) {
            for (unsigned j = 0; j < palavras; ++j) {
                suportes[j * grupos + c / COLUNAS_POR_GRUPO] |= tabela[c * palavras + j];
            }
        }
    }
    uint32_t aleatorias = 0;
    uint32_t medidas_aplicadas = 0;
    for (unsigned t = 0; t < camadas; ++t) {
        unsigned inicio = (rodada + t) & 1;
        for (unsigned a = inicio; a < n; a += 2) {
            unsigned b = a + 1 == n ? 0 : a + 1;
            uint64_t *x_a = tabela + 2 * a * palavras;
            uint64_t *x_b = tabela + 2 * b * palavras;
            uint64_t *z_a = x_a + palavras, *z_b = x_b + palavras;
            unsigned indice = rng_portas ? sortear_porta(rng_portas) : *portas++;
            const uint8_t *mapa = mapas + 4 * indice;
            if (palavras == 16 || palavras == 32) {
                porta_vetorial(x_a, x_b, z_a, z_b, mapa, palavras);
            } else {
                porta(x_a, x_b, z_a, z_b, mapa, palavras);
            }
            if (suportes) {
                unsigned ga = (2 * a) / COLUNAS_POR_GRUPO;
                unsigned gb = (2 * b) / COLUNAS_POR_GRUPO;
                /* Uma combinação interna não amplia o suporte do grupo. */
                if (ga != gb) {
                    for (unsigned j = 0; j < palavras; ++j) {
                        suportes[j * grupos + ga] |= x_a[j] | z_a[j];
                        suportes[j * grupos + gb] |= x_b[j] | z_b[j];
                    }
                }
            }
        }
        for (unsigned q = 0; q < n; ++q) {
            int aplicar = rng_medidas ? limiar && sortear_medida(rng_medidas, limiar) : *medidas++;
            if (aplicar) {
                ++medidas_aplicadas;
                aleatorias += medir(tabela, n, q, palavras, suportes, grupos);
            }
        }
    }
    if (total_medidas) {
        *total_medidas = medidas_aplicadas;
    }
    return aleatorias;
}

EXPORTAR uint32_t anel_avancar(uint64_t *tabela, unsigned n, unsigned rodada,
                              unsigned camadas, const uint8_t *mapas,
                              const uint16_t *portas, const uint8_t *medidas) {
    /* O compilador desenrola os blocos correspondentes ao plano de 16N. */
    unsigned palavras = (n + 63) / 64;
    switch (palavras) {
    case 1: return avancar(tabela, n, 1, rodada, camadas, mapas, portas, medidas, 0, 0, 0, 0, 0);
    case 2: return avancar(tabela, n, 2, rodada, camadas, mapas, portas, medidas, 0, 0, 0, 0, 0);
    case 4: return avancar(tabela, n, 4, rodada, camadas, mapas, portas, medidas, 0, 0, 0, 0, 0);
    case 8: return avancar(tabela, n, 8, rodada, camadas, mapas, portas, medidas, 0, 0, 0, 0, 0);
    default: return avancar(tabela, n, palavras, rodada, camadas, mapas, portas, medidas, 0, 0, 0, 0, 0);
    }
}

EXPORTAR uint32_t anel_avancar_agrupado(uint64_t *tabela, unsigned n, unsigned rodada,
                                       unsigned camadas, const uint8_t *mapas,
                                       const uint16_t *portas, const uint8_t *medidas,
                                       uint64_t *suportes) {
    unsigned palavras = (n + 63) / 64;
    return avancar(tabela, n, palavras, rodada, camadas, mapas, portas, medidas, suportes, 0, 0, 0, 0);
}

EXPORTAR uint32_t anel_avancar_gerado(uint64_t *tabela, unsigned n, unsigned rodada,
                                     unsigned camadas, const uint8_t *mapas,
                                     uint64_t *suportes, uint32_t *rng_portas,
                                     uint32_t *rng_medidas, uint64_t limiar,
                                     uint32_t *total_medidas) {
    if (n == 2048) {
        return avancar(tabela, 2048, 32, rodada, camadas, mapas, 0, 0,
                       suportes, rng_portas, rng_medidas, limiar, total_medidas);
    }
    if (n == 1024) {
        return avancar(tabela, 1024, 16, rodada, camadas, mapas, 0, 0,
                       suportes, rng_portas, rng_medidas, limiar, total_medidas);
    }
    return avancar(tabela, n, (n + 63) / 64, rodada, camadas, mapas, 0, 0,
                   suportes, rng_portas, rng_medidas, limiar, total_medidas);
}
