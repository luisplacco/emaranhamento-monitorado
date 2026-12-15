# Emaranhamento monitorado

Circuitos quânticos locais em um anel intercalam portas que espalham o
emaranhamento e medidas que podem desfazê-lo. O simulador acompanha estados
estabilizadores, uma representação que permite estudar cadeias grandes sem
guardar todas as amplitudes do estado.

A primeira etapa enumera as 720 ações simpléticas das portas Clifford de
dois qubits. O motor mede a entropia de um subsistema e aplica projeções em Z.

```powershell
python -m unittest discover -s tests -v
```
