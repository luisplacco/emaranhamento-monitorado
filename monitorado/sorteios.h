/* Estado MT19937 exportado por random.Random.getstate() no Python. */
#ifndef MONITORADO_SORTEIOS_H
#define MONITORADO_SORTEIOS_H

#include <stdint.h>

static inline uint32_t proxima_palavra(uint32_t estado[625]) {
    if (estado[624] == 624) {
        for (unsigned i = 0; i < 624; ++i) {
            uint32_t y = (estado[i] & UINT32_C(0x80000000))
                       | (estado[(i + 1) % 624] & UINT32_C(0x7fffffff));
            estado[i] = estado[(i + 397) % 624] ^ (y >> 1)
                      ^ ((0U - (y & 1U)) & UINT32_C(0x9908b0df));
        }
        estado[624] = 0;
    }
    uint32_t y = estado[estado[624]++];
    y ^= y >> 11;
    y ^= (y << 7) & UINT32_C(0x9d2c5680);
    y ^= (y << 15) & UINT32_C(0xefc60000);
    return y ^ (y >> 18);
}

static inline unsigned sortear_porta(uint32_t estado[625]) {
    unsigned valor;
    do {
        valor = proxima_palavra(estado) >> 22;
    } while (valor >= 720);
    return valor;
}

static inline int sortear_medida(uint32_t estado[625], uint64_t limiar) {
    uint64_t alta = proxima_palavra(estado) >> 5;
    uint64_t baixa = proxima_palavra(estado) >> 6;
    return ((alta << 26) | baixa) < limiar;
}

#endif
