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

# --- Definição dos Cenários de Teste ---

# Cenário 1: Alta Localidade Temporal (Favorece LRU) 
# Uma sequência é acessada e, em seguida, acessada novamente.
# LRU manterá os itens recentes (1,2,3,4) na cache.
# LFU pode remover (1,2,3,4) se 5,6,7,8 forem acessados com frequência suficiente.
scenario_temporal = [1, 2, 3, 4, 1, 2, 3, 4, 5, 6, 7, 8, 1, 2, 3, 4]

# Cenário 2: Acesso Repetitivo a Subconjunto (Favorece LFU) 
# Itens (1, 2) são acessados muitas vezes, mas não recentemente.
# LRU irá descartar (1, 2) quando (3,4,5,6) forem acessados.
# LFU manterá (1, 2) pois sua frequência é alta.
scenario_frequency = [1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 3, 4, 5, 6, 7, 8]

# Cenário 3: Híbrido (Não trivial) 
# Um "scan" (varredura) de dados.
# Ambas as políticas tendem a ter desempenho ruim aqui, mas podem diferir.
scenario_hybrid_scan = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]

# --- Execução dos Experimentos ---
if __name__ == "__main__":
    
    # Tamanho da cache para os testes (você deve variar isso no seu relatório)
    TAMANHO_CACHE = 5 

    print("\n=== CENÁRIO 1: ALTA LOCALIDADE TEMPORAL ===")
    run_simulation(LRUCache, TAMANHO_CACHE, scenario_temporal)
    run_simulation(LFUCache, TAMANHO_CACHE, scenario_temporal)

    print("\n=== CENÁRIO 2: ACESSO REPETITIVO (FREQUÊNCIA) ===")
    run_simulation(LRUCache, TAMANHO_CACHE, scenario_frequency)
    run_simulation(LFUCache, TAMANHO_CACHE, scenario_frequency)
    
    print("\n=== CENÁRIO 3: HÍBRIDO (SCAN) ===")
    run_simulation(LRUCache, TAMANHO_CACHE, scenario_hybrid_scan)
    run_simulation(LFUCache, TAMANHO_CACHE, scenario_hybrid_scan)