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

INLINE unsigned medir(uint64_t *tabela, unsigned n, unsigned q, unsigned palavras) {
    const uint64_t *xq = tabela + 2 * q * palavras;
    unsigned bloco = 0;
    while (bloco < palavras && xq[bloco] == 0) {
        ++bloco;
    }
    if (bloco == palavras) {
        return 0;
    }

    uint64_t anti[8];
    for (unsigned j = 0; j < palavras; ++j) {
        anti[j] = xq[j];
    }
    uint64_t pivo = anti[bloco] & (0 - anti[bloco]);
    for (unsigned c = 0; c < 2 * n; ++c) {
        uint64_t *coluna = tabela + c * palavras;
        if (coluna[bloco] & pivo) {
            for (unsigned j = 0; j < palavras; ++j) {
                coluna[j] ^= anti[j];
            }
        }
    }
    tabela[(2 * q + 1) * palavras + bloco] |= pivo;
    return 1;
}

INLINE uint32_t avancar(uint64_t *tabela, unsigned n, unsigned palavras,
                        unsigned rodada, unsigned camadas, const uint8_t *mapas,
                        const uint16_t *portas, const uint8_t *medidas) {
    uint32_t aleatorias = 0;
    for (unsigned t = 0; t < camadas; ++t) {
        unsigned inicio = (rodada + t) & 1;
        for (unsigned a = inicio; a < n; a += 2) {
            unsigned b = a + 1 == n ? 0 : a + 1;
            uint64_t *x_a = tabela + 2 * a * palavras;
            uint64_t *x_b = tabela + 2 * b * palavras;
            porta(x_a, x_b, x_a + palavras, x_b + palavras,
                  mapas + 4 * *portas++, palavras);
        }
        for (unsigned q = 0; q < n; ++q) {
            if (*medidas++) {
                aleatorias += medir(tabela, n, q, palavras);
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
    case 1: return avancar(tabela, n, 1, rodada, camadas, mapas, portas, medidas);
    case 2: return avancar(tabela, n, 2, rodada, camadas, mapas, portas, medidas);
    case 4: return avancar(tabela, n, 4, rodada, camadas, mapas, portas, medidas);
    case 8: return avancar(tabela, n, 8, rodada, camadas, mapas, portas, medidas);
    default: return avancar(tabela, n, palavras, rodada, camadas, mapas, portas, medidas);
    }
}
