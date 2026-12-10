from database.DB_connect import DBConnect

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def get_rotte_prima_di_anno(anno: int):
        cnx = DBConnect.get_connection()
        if cnx is None:
            print("Errore nella connessione al database")
            return None

        cursor = cnx.cursor(dictionary=True)

        query = """
                SELECT r.id_magazzino1,
                       r.id_magazzino2,
                       r.distanza,
                       r.tipo_strada,
                       m1.nome AS nome1,
                       m2.nome AS nome2,
                       m1.citta AS citta1,
                       m2.citta AS citta2
                FROM rotta r
                JOIN magazzino m1 ON m1.id = r.id_magazzino1
                JOIN magazzino m2 ON m2.id = r.id_magazzino2
                WHERE r.anno <= %s
                """

        try:
            cursor.execute(query, (anno,))
            return cursor.fetchall()
        finally:
            cursor.close()
            cnx.close()
