from typing import List, Dict, Any, Optional

def busqueda_binaria_recursiva(lista: List[Dict], campo: str, valor: Any, izquierda: int=0, derecha: Optional[int]=None) -> Optional[int]:
    if derecha is None:
        derecha = len(lista) - 1
    if izquierda > derecha:
        return None
    medio = (izquierda + derecha) // 2
    valor_medio = lista[medio].get(campo)
    if valor_medio == valor:
        return medio
    elif str(valor_medio).lower() < str(valor).lower():
        return busqueda_binaria_recursiva(lista, campo, valor, medio + 1, derecha)
    else:
        return busqueda_binaria_recursiva(lista, campo, valor, izquierda, medio - 1)

def merge_sort(lista: List[Dict], campo: str, ascendente: bool=True) -> List[Dict]:
    if len(lista) <= 1:
        return lista
    medio = len(lista) // 2
    izquierda = merge_sort(lista[:medio], campo, ascendente)
    derecha = merge_sort(lista[medio:], campo, ascendente)
    return _mezclar(izquierda, derecha, campo, ascendente)

def _mezclar(izq: List[Dict], der: List[Dict], campo: str, asc: bool) -> List[Dict]:
    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        val_izq = str(izq[i].get(campo, '')).lower()
        val_der = str(der[j].get(campo, '')).lower()
        if (val_izq <= val_der) == asc:
            resultado.append(izq[i])
            i += 1
        else:
            resultado.append(der[j])
            j += 1
    resultado.extend(izq[i:])
    resultado.extend(der[j:])
    return resultado

def filtrar_recursivo(elementos: List[Dict], filtros: List[tuple], indice: int=0) -> List[Dict]:
    if indice >= len(filtros) or not elementos:
        return elementos
    campo, valor = filtros[indice]
    filtrados = [e for e in elementos if str(valor).lower() in str(e.get(campo, '')).lower()]
    return filtrar_recursivo(filtrados, filtros, indice + 1)

def construir_arbol_categorias(libros: List[Dict]) -> Dict:
    arbol = {}
    for libro in libros:
        cat = libro.get('categoria', 'Sin categoría')
        editorial = libro.get('editorial', 'Desconocida')
        if cat not in arbol:
            arbol[cat] = {}
        if editorial not in arbol[cat]:
            arbol[cat][editorial] = []
        arbol[cat][editorial].append(libro)
    return arbol

def buscar_en_arbol(arbol: Dict, termino: str) -> List[Dict]:
    resultados = []
    _buscar_nodo(arbol, termino.lower(), resultados)
    return resultados

def _buscar_nodo(nodo: Any, termino: str, resultados: List):
    if isinstance(nodo, dict):
        for clave, valor in nodo.items():
            if termino in str(clave).lower():
                _recolectar_hojas(valor, resultados)
            else:
                _buscar_nodo(valor, termino, resultados)
    elif isinstance(nodo, list):
        for item in nodo:
            if isinstance(item, dict):
                valores = ' '.join((str(v).lower() for v in item.values()))
                if termino in valores:
                    resultados.append(item)

def _recolectar_hojas(nodo: Any, resultados: List):
    if isinstance(nodo, dict):
        for valor in nodo.values():
            _recolectar_hojas(valor, resultados)
    elif isinstance(nodo, list):
        resultados.extend([i for i in nodo if isinstance(i, dict)])

def suma_recursiva(lista: List[float], indice: int=0) -> float:
    if indice >= len(lista):
        return 0.0
    return lista[indice] + suma_recursiva(lista, indice + 1)

def maximo_recursivo(lista: List[float], indice: int=0, maximo: float=float('-inf')) -> float:
    if indice >= len(lista):
        return maximo
    return maximo_recursivo(lista, indice + 1, max(maximo, lista[indice]))

def contar_recursivo(elementos: List[Dict], campo: str, valor: Any, indice: int=0) -> int:
    if indice >= len(elementos):
        return 0
    coincide = 1 if elementos[indice].get(campo) == valor else 0
    return coincide + contar_recursivo(elementos, campo, valor, indice + 1)
