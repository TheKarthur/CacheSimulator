from collections import OrderedDict

class CacheSimulator:
    """
    Classe base para o simulador de cache.
    Rastreia hits e misses.
    """
    def __init__(self, cache_size):
        if cache_size <= 0:
            raise ValueError("O tamanho da cache deve ser maior que 0")
        self.cache_size = cache_size
        self.hits = 0
        self.misses = 0
        # self.cache armazena os dados
        self.cache = {}

    def access(self, item_key):
        """
        Método público principal para acessar um item.
        """
        if item_key in self.cache:
            self.hits += 1
            self._handle_hit(item_key)
        else:
            self.misses += 1
            self._handle_miss(item_key)

    def _handle_hit(self, item_key):
        """Método privado para lógica de acerto (hit)."""
        # A ser implementado pelas subclasses
        raise NotImplementedError

    def _handle_miss(self, item_key):
        """Método privado para lógica de falta (miss)."""
        # A ser implementado pelas subclasses
        raise NotImplementedError

    def get_stats(self):
        """Retorna as estatísticas de hits e misses."""
        total_accesses = self.hits + self.misses
        hit_rate = (self.hits / total_accesses) * 100 if total_accesses > 0 else 0
        miss_rate = (self.misses / total_accesses) * 100 if total_accesses > 0 else 0
        
        return {
            "hits": self.hits,
            "misses": self.misses,
            "total_accesses": total_accesses,
            "hit_rate_percent": f"{hit_rate:.2f}%",
            "miss_rate_percent": f"{miss_rate:.2f}%"
        }

# Implementação da política Least Recently Used (LRU)
class LRUCache(CacheSimulator):
    """
    Implementa a política de substituição LRU.
    Usa um OrderedDict para rastrear a ordem de acesso.
    """
    def __init__(self, cache_size):
        super().__init__(cache_size)
        # OrderedDict funciona como um dicionário e uma lista ligada
        self.cache = OrderedDict()

    def _handle_hit(self, item_key):
        # Move o item acessado para o final (MRU - Most Recently Used)
        self.cache.move_to_end(item_key)

    def _handle_miss(self, item_key):
        if len(self.cache) >= self.cache_size:
            # Remove o item do início (LRU - Least Recently Used)
            # popitem(last=False) remove o primeiro item (LRU)
            self.cache.popitem(last=False)
        
        # Adiciona o novo item ao final (MRU)
        self.cache[item_key] = True # O valor (True) é irrelevante aqui


# Implementação da política Least Frequently Used (LFU)
class LFUCache(CacheSimulator):
    """
    Implementa a política de substituição LFU.
    Usa um dicionário de frequência para rastrear acessos.
    """
    def __init__(self, cache_size):
        super().__init__(cache_size)
        self.cache = {}
        # Dicionário para contar a frequência de cada item
        self.freq = {}

    def _handle_hit(self, item_key):
        # Aumenta a frequência do item
        self.freq[item_key] += 1

    def _handle_miss(self, item_key):
        if len(self.cache) >= self.cache_size:
            # Encontra o item menos frequentemente usado
            # min() com uma chave lambda encontra a chave (item) 
            # com o menor valor (frequência) no dicionário self.freq
            lfu_item_key = min(self.freq, key=self.freq.get)
            
            # Remove o item LFU da cache e do rastreador de frequência
            del self.cache[lfu_item_key]
            del self.freq[lfu_item_key]
        
        # Adiciona o novo item
        self.cache[item_key] = True
        self.freq[item_key] = 1 # Frequência inicial é 1



def run_simulation(cache_class, cache_size, access_sequence):
    """Função auxiliar para rodar uma simulação e imprimir os resultados."""
    cache_instance = cache_class(cache_size)
    
    for item in access_sequence:
        cache_instance.access(item)
        
    print(f"--- Resultados para {cache_class.__name__} (Tamanho: {cache_size}) ---")
    print(f"Sequência de acesso: {access_sequence}")
    stats = cache_instance.get_stats()
    print(f"Hits: {stats['hits']}, Misses: {stats['misses']}")
    print(f"Taxa de Hit: {stats['hit_rate_percent']}")
    print("-" * (30 + len(cache_class.__name__)))
    return stats

# --- Execução dos Experimentos ---
if __name__ == "__main__":
    
    # Tamanho da cache para os testes (conforme solicitado)
    TAMANHO_CACHE = 8

    print(f"=== INICIANDO SIMULAÇÕES COM TAMANHO DE CACHE: {TAMANHO_CACHE} ===\n")

    # --- Cenário 1: Alta Localidade Temporal (Favorece LRU) ---
    # (Este cenário da rodada anterior já é muito bom para o LRU)
    # LFU será "poluído" por itens de alta frequência (1-5) que se tornam "velhos".
    # LRU se adaptará ao novo conjunto de trabalho (10-17).
    part1 = [1, 2, 3, 4, 5] * 10  # 50 acessos
    part2 = [10, 11, 12, 13, 14, 15, 16, 17] * 6 # 48 acessos
    part3 = [1, 2] # 2 acessos
    scenario_temporal = part1 + part2 + part3  # Total = 100 acessos
    
    print("\n=== CENÁRIO 1: ALTA LOCALIDADE TEMPORAL (Favorece LRU) ===")
    print(f"Análise: LFU deve ter desempenho ruim por manter '1-5' (frequência alta, mas velhos).")
    print(f"LRU deve ter bom desempenho por se adaptar ao novo conjunto '10-17'.\n")
    run_simulation(LRUCache, TAMANHO_CACHE, scenario_temporal)
    run_simulation(LFUCache, TAMANHO_CACHE, scenario_temporal)


    # --- Cenário 2: Acesso Repetitivo (Favorece LFU)
    # Este cenário é projetado para maximizar a diferença.
    # [1,2,3] são acessados 7x. Frequência alta.
    # [10-17] (8 itens) são acessados 1x. Frequência baixa.
    # O "poluente" [10-17] tem o tamanho EXATO da cache (8).
    # LRU: [1,2,3] são acessados, depois [10-17] são acessados, 
    #      o que remove [1,2,3] da cache. No próximo loop, são misses.
    # LFU: [1,2,3] ganham frequência 7. [10-17] ganham frequência 1.
    #      LFU sempre removerá [10-17] para manter [1,2,3].
    loop_part = ([1, 2, 3] * 7) + list(range(10, 18)) # (21+8) = 29 acessos
    scenario_frequency = (loop_part * 3) + ([1, 2, 3] * 4) + [1] # (29*3) + 12 + 1 = 100 acessos
    
    print("\n=== CENÁRIO 2: ACESSO REPETITIVO (Favorece LFU) - AJUSTADO ===")
    print(f"Análise: LRU terá muitos misses, pois o conjunto [10-17] (8 itens) 'lava' a cache.")
    print(f"LFU terá muitos hits, pois [1,2,3] têm frequência alta e serão preservados.\n")
    run_simulation(LRUCache, TAMANHO_CACHE, scenario_frequency)
    run_simulation(LFUCache, TAMANHO_CACHE, scenario_frequency)
    
    
    # --- Cenário 3: Híbrido 
    # Padrão de "conjunto de trabalho deslizante" (sliding window).
    # Começa com [1-8], depois muda para [5-12].
    # Ambos terão hits, mas reagirão de forma diferente.
    # LRU se adapta rapidamente ao novo conjunto [5-12].
    # LFU fica "preso" aos itens de alta frequência [1-4] por mais tempo.
    part1_hybrid = list(range(1, 9)) * 5  # 40 acessos. Cache [1-8]. Freqs: 1-8 (5)
    part2_hybrid = list(range(5, 13)) * 5 # 40 acessos. Cache "desliza" para [5-12].
    part3_hybrid = list(range(1, 13))     # 12 acessos. Acessa ambos os conjuntos.
    part4_hybrid = [1, 5, 9] * 2 + [1, 5]  # 8 acessos. Foca em itens específicos.
    scenario_hybrid = part1_hybrid + part2_hybrid + part3_hybrid + part4_hybrid # 100 acessos

    print("\n=== CENÁRIO 3: HÍBRIDO (CONJUNTO DESLIZANTE) - AJUSTADO ===")
    print(f"Análise: Ambos terão hits. LRU deve se adaptar mais rápido à 'mudança'")
    print(f"de [1-8] para [5-12]. O desempenho deve ser mais próximo e não-zero.\n")
    run_simulation(LRUCache, TAMANHO_CACHE, scenario_hybrid)
    run_simulation(LFUCache, TAMANHO_CACHE, scenario_hybrid)