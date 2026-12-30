# CacheSimulator

Simulador de políticas de substituição de memória cache em Python, com contabilização de **hits**, **misses** e taxas percentuais de acerto/falta.

## Políticas Implementadas

- **LRU (`LRUCache`)** — *Least Recently Used*: remove o item acessado há mais tempo utilizando `collections.OrderedDict`.
- **LFU (`LFUCache`)** — *Least Frequently Used*: remove o item com menor frequência de acessos acumulada.

## Como executar

Requer Python 3.x (apenas biblioteca padrão):

```bash
python main.py
```

O script executa simulações comparando as políticas de substituição e imprime as estatísticas (`hits`, `misses`, `hit_rate_percent` e `miss_rate_percent`).
