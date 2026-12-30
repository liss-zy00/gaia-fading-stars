# Caça a apagões no Gaia DR4

Procura estrelas que perdem brilho, lendo pela internet só as colunas necessárias do Gaia DR4.

- `ceu.py <conexões>`: céu inteiro pela tabela VariSummary; retoma de onde parou.
- `curva.py ID ...`: curva completa (G, BP, RP) de uma estrela.
- `cacar.py`, `conferir.py`, `ver.py`: busca antiga pelas curvas completas (1% do céu).
- `remoto.py`: leitura parcial de parquet pela internet.

Precisa de `numpy` e `pyarrow`, e das listas `_data_file_sizes.txt` das tabelas EpochPhotometry (`lista.txt`)
e VariSummary (`ceu_lista.txt`). Busca parecida e anterior: Frostbyrne/gaia-dr4-fading-stars (07/12/2026).
