import networkx as nx

from database.dao import DAO
from model.magazzino import Magazzino

FATTORE_STRADA = {
    "autostrada": 1.0,
    "statale": 1.5,
    "sterrata": 2
}

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()
        nodi = {}
        rotte = DAO.get_rotte_prima_di_anno(year)
        for r in rotte:
            info_magazzino_1 = (r["id_magazzino1"], r["nome1"], r["citta1"])
            info_magazzino_2 = (r["id_magazzino2"], r["nome2"], r["citta2"])

            if info_magazzino_1[0] not in nodi:
                nodi[info_magazzino_1[0]] = Magazzino(info_magazzino_1[0], info_magazzino_1[1], info_magazzino_1[2])

            if info_magazzino_2[0] not in nodi:
                nodi[info_magazzino_2[0]] = Magazzino(info_magazzino_2[0], info_magazzino_2[1], info_magazzino_2[2])

            peso = float(r["distanza"]) * FATTORE_STRADA[r["tipo_strada"]]

            self.G.add_edge(nodi[r["id_magazzino1"]], nodi[r["id_magazzino2"]], weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:
            return None, None
        pesi = []
        for _, _, data in self.G.edges(data=True):
            pesi.append(data['weight'])
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0

        for _, _, data in self.G.edges(data=True):
            if data["weight"] < soglia:
                minori += 1
            elif data["weight"] > soglia:
                maggiori += 1
        return minori, maggiori


    """Implementare la parte di ricerca del cammino minimo"""
    def _filtra_grafo(self, soglia):
        H = nx.Graph()
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                H.add_edge(u, v, weight=data["weight"])
        return H

    def get_cammino_minimo(self, soglia):
        H = self._filtra_grafo(soglia)
        migliore = []
        costo_migliore = float("inf")
        for u, (dist, paths) in nx.all_pairs_dijkstra(H, weight="weight"):
            for v, path in paths.items():
                if u.id >= v.id:
                    continue
                costo = dist[v]
                if len(path) == 2:
                    K = H.copy()
                    K.remove_edge(u, v)
                    try:
                        costo, path = nx.single_source_dijkstra(K, u, v, weight="weight")
                    except nx.NetworkXNoPath:
                        continue
                if costo < costo_migliore:
                    costo_migliore = costo
                    migliore = path

        if not migliore:
            return [], 0

        return list(migliore), costo_migliore

    def get_archi_cammino(self, cammino):
        archi = []
        for i in range(len(cammino) - 1):
            a = cammino[i]
            b = cammino[i+1]
            archi.append((a, b, self.G[a][b]["weight"]))
        return archi