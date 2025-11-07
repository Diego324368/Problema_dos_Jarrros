from collections import deque
import time

class EstadoJarros: 
    def __init__(self, jarro4, jarro3, pai=None, acao=None):
        self.jarro4 = jarro4
        self.jarro3 = jarro3
        self.pai = pai
        self.acao = acao
    
    def eh_objetivo(self):
        return self.jarro4 == 2 or self.jarro3 == 2
    
    def __eq__(self, other):
        return self.jarro4 == other.jarro4 and self.jarro3 == other.jarro3
    
    def __hash__(self):
        return hash((self.jarro4, self.jarro3))
    
    def __str__(self):
        return f"({self.jarro4}, {self.jarro3})"

    def gerar_sucessores(self):
        sucessores = []

        if self.jarro4 < 4:
            novo_estado = EstadoJarros(4, self.jarro3, self, "Encher jarro 4L")
            sucessores.append(novo_estado)
        
        if self.jarro3 < 3:
            novo_estado = EstadoJarros(self.jarro4, 3, self, "Encher jarro 3L")
            sucessores.append(novo_estado)

        if self.jarro4 > 0:
            novo_estado = EstadoJarros(0, self.jarro3, self, "Esvaziar jarro 4L")
            sucessores.append(novo_estado)

        if self.jarro3 > 0:
            novo_estado = EstadoJarros(self.jarro4, 0, self, "Esvaziar jarro 3L")
            sucessores.append(novo_estado)

        if self.jarro4 > 0 and self.jarro3 < 3:
            quantidade = min(self.jarro4, 3 - self.jarro3)
            novo_estado = EstadoJarros(
                self.jarro4 - quantidade, 
                self.jarro3 + quantidade, 
                self, 
                f"Transferir {quantidade}L de 4L para 3L"
            )
            sucessores.append(novo_estado)

        if self.jarro3 > 0 and self.jarro4 < 4:
            quantidade = min(self.jarro3, 4 - self.jarro4)
            novo_estado = EstadoJarros(
                self.jarro4 + quantidade, 
                self.jarro3 - quantidade, 
                self, 
                f"Transferir {quantidade}L de 3L para 4L"
            )
            sucessores.append(novo_estado)        
        
        return sucessores

class ResolvedorJarros:
    def __init__(self):
        self.nos_expandidos = 0 
        self.caminho_solucao = []

    def reiniciar_estatisticas(self):
        self.nos_expandidos = 0
        self.caminho_solucao = []

    def obter_caminho_solucao(self, estado_objetivo):
        caminho = []
        atual = estado_objetivo

        while atual is not None:
            caminho.append(atual)
            atual = atual.pai

        return list(reversed(caminho))
    
    def busca_largura(self, estado_inicial):
        inicio = time.time()
        self.reiniciar_estatisticas()

        if estado_inicial.eh_objetivo():
            self.caminho_solucao = self.obter_caminho_solucao(estado_inicial)
            tempo_decorrido = time.time() - inicio  
            return self.mostrar_solucao("Busca em Largura", tempo_decorrido)

        fronteira = deque([estado_inicial])
        visitados = set()
        visitados.add(estado_inicial)

        while fronteira:
            estado_atual = fronteira.popleft()
            self.nos_expandidos += 1

            for sucessor in estado_atual.gerar_sucessores():
                if sucessor not in visitados: 
                    if sucessor.eh_objetivo():
                        self.caminho_solucao = self.obter_caminho_solucao(sucessor)
                        tempo_decorrido = time.time() - inicio  
                        return self.mostrar_solucao("Busca em Largura", tempo_decorrido)  
                    
                    fronteira.append(sucessor)
                    visitados.add(sucessor)
        
        tempo_decorrido = time.time() - inicio  
        self.mostrar_solucao("Busca em Largura", tempo_decorrido)

    def busca_profundidade(self, estado_inicial, profundidade_maxima=20):
        inicio = time.time()
        self.reiniciar_estatisticas()

        def dfs_recursivo(estado, profundidade, visitados):
            if profundidade > profundidade_maxima:
                return None
            
            self.nos_expandidos += 1
            visitados.add(estado)

            if estado.eh_objetivo():
                return estado
            
            for sucessor in estado.gerar_sucessores():
                if sucessor not in visitados:
                    resultado = dfs_recursivo(sucessor, profundidade + 1, visitados)
                    if resultado is not None:
                        return resultado
                    
            return None
        
        visitados = set()
        estado_objetivo = dfs_recursivo(estado_inicial, 0, visitados)

        tempo_decorrido = time.time() - inicio
        if estado_objetivo is not None:
            self.caminho_solucao = self.obter_caminho_solucao(estado_objetivo)
        self.mostrar_solucao("Busca em Profundidade", tempo_decorrido)

    def mostrar_solucao(self, nome_algoritmo, tempo_execucao):  
        if not self.caminho_solucao:
            print(f"{nome_algoritmo}: Nenhuma solução encontrada.")
            return 
    
        print(f"\n{nome_algoritmo}:")
        print(f"Tempo de execução: {tempo_execucao:.6f} segundos")
        print(f"Nós expandidos: {self.nos_expandidos}")
        print(f"Profundidade da solução: {len(self.caminho_solucao) - 1}")
        print("\nCaminho da solução:")

        for i, estado in enumerate(self.caminho_solucao):
            if i == 0:
                print(f"Estado inicial: {estado}")
            else:
                print(f"Passo {i}: {estado.acao} → {estado}")

    def busca_aprofundamento_iterativo(self, estado_inicial, profundidade_maxima=50):
        inicio = time.time()
        self.reiniciar_estatisticas()
        
        for limite_atual in range(profundidade_maxima + 1):
            self.nos_expandidos = 0 
            visitados = set()
            
            def dls(estado, profundidade):
                if profundidade > limite_atual:
                    return None
                    
                self.nos_expandidos += 1
                visitados.add(estado)
                
                if estado.eh_objetivo():
                    return estado
                    
                for sucessor in estado.gerar_sucessores():
                    if sucessor not in visitados:
                        resultado = dls(sucessor, profundidade + 1)
                        if resultado is not None:
                            return resultado
                return None
            
            estado_objetivo = dls(estado_inicial, 0)
            
            if estado_objetivo is not None:
                self.caminho_solucao = self.obter_caminho_solucao(estado_objetivo)
                tempo_decorrido = time.time() - inicio
                self.mostrar_solucao("Busca com Aprofundamento Iterativo", tempo_decorrido)
                return
        
        tempo_decorrido = time.time() - inicio
        self.mostrar_solucao("Busca com Aprofundamento Iterativo", tempo_decorrido)

def main():
    print("=== SOLUÇÃO DO PROBLEMA DOS JARROS D'ÁGUA ===")
    print("Jarro de 4L e Jarro de 3L - Objetivo: 2L em qualquer jarro")
    
    
    estado_inicial = EstadoJarros(0, 0)
    resolvedor = ResolvedorJarros()
    
    resolvedor.busca_largura(estado_inicial)
    resolvedor.busca_profundidade(estado_inicial)
    resolvedor.busca_aprofundamento_iterativo(estado_inicial)
    
   
    print("=== ANÁLISE COMPARATIVA ===:")
    print("- Busca em Largura: Encontra solução ótima")
    print("- Busca em Profundidade: Pode encontrar solução não ótima")
    print("- Aprofundamento Iterativo: Combina vantagens de ambos")
    

if __name__ == "__main__":
    main()