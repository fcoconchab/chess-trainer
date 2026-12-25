#!/usr/bin/env python3
"""
Mapa de la apertura v2.5.8 (Londres y Escandinava): tronco común, el único momento de decidir, las dos variantes
principales (con su tablero y flechas) y el final común que lleva al plan de medio juego.

Escribe op["mapa"] en data/repertorio/<clave>.json con tools/datos.py. Las FEN salen de las propias ramas
(rama + número de medias jugadas), así que el tablero del mapa es exactamente una posición de lo que practicas.
Uso: python tools/mapa_258.py   (después: python tools/datos.py --check)
"""
import os, sys, json
import chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos

REPO = datos.REPO_DIR

MAPAS = {
    "londres": {
        "tronco": {"jugadas": "1.d4 d5 2.Bf4 Nf6 3.e3",
                   "texto": "Peón a d4 y alfil a f4 antes de cerrar con e3. Contra casi todo se juega igual."},
        "pregunta": "¿Juega ...c5 y su dama ataca tu peón de b2 con ...Qb6?",
        "variantes": [
            {"rama": "lon_main", "plies": 12, "ultima": "Bd6",
             "si": "No: juega ...e6, ...c5, ...Nc6 y ...Bd6",
             "tu": "Nd2, c3 y Ngf3. Si su alfil va a d6, Bg3. Después Bd3, rompes con e4-e5 y enrocas.",
             "porque": "Su alfil de d6 quiere cambiar tu alfil de f4. Con Bg3, si cambia, recapturas con hxg3: tu peón va hacia el centro y se abre la columna h para tu torre. Tu dama se queda en d1.",
             "flechas": [["d6", "f4", "r"], ["f4", "g3", "g"]],
             "pie": "Su alfil de d6 quiere cambiar el tuyo: Bg3."},
            {"rama": "lon_qb6", "plies": 10, "ultima": "Qb6",
             "si": "Sí: juega ...c5, ...Nc6 y ...Qb6",
             "tu": "Qb3: defiendes b2 y ofreces cambiar damas. Si juega ...c4, la dama vuelve a c2. Después e4, Ngf3, Be2, e5 y enroque.",
             "porque": "Tu alfil salió de c1 y dejó b2 sin defensa: su dama lo ataca. Qb3 lo defiende, y si cambia damas, axb3 te abre la columna a.",
             "nota": "Si juega ...c5 ya en la jugada 2, es la misma idea: Qb3 cuando su dama vaya a b6.",
             "flechas": [["b6", "b2", "r"], ["d1", "b3", "g"]],
             "pie": "Su dama ataca b2: Qb3 lo defiende."},
        ],
        "diferencia": "Lo único que cambia es tu dama: si no te ataca b2, se queda en d1; si te ataca b2 con ...Qb6, va a b3.",
        "final": "Las dos terminan igual en lo importante: peón en e5, su caballo echado de f6 y tu rey enrocado. Ahí empieza el plan de medio juego.",
    },
    "escandinava": {
        "tronco": {"jugadas": "1.e4 d5 2.exd5 Qxd5 3.Nc3 Qa5 4.d4 Nf6",
                   "texto": "Comes con la dama, la llevas a a5 (lejos de sus piezas) y sacas el caballo."},
        "pregunta": "En la jugada 5, ¿saca el caballo (5.Nf3) o el alfil (5.Bd2)?",
        "variantes": [
            {"rama": "sc_nf3", "plies": 9, "ultima": "Nf3",
             "si": "5.Nf3",
             "tu": "Bf5 primero. Después e6, c6, Bb4, Qc7, Nbd7 y enroque corto.",
             "porque": "Si juegas e6 antes de sacar el alfil, tu alfil de c8 queda encerrado detrás de tus peones.",
             "flechas": [["c8", "f5", "g"], ["e7", "e6", "y"]],
             "pie": "Primero el alfil afuera; después e6."},
            {"rama": "sc_bd2c6", "plies": 9, "ultima": "Bd2",
             "si": "5.Bd2",
             "tu": "c6 primero. Después Bf5 y e6: llegas a la misma posición que contra 5.Nf3.",
             "porque": "Su alfil de d2 está detrás de su caballo, apuntando a tu dama: si el caballo salta a b5 o d5, destapa el ataque. c6 le quita esas casillas. Y si sacas Bf5 primero, Qf3 ataca a la vez tu alfil y tu peón de b7.",
             "flechas": [["c3", "b5", "r"], ["c3", "d5", "r"], ["d2", "a5", "r"], ["c7", "c6", "g"]],
             "pie": "Su caballo puede saltar y destapar el alfil contra tu dama: c6 lo frena."},
        ],
        "diferencia": "Lo único que cambia es el orden: contra 5.Nf3, primero el alfil (Bf5); contra 5.Bd2, primero el peón (c6).",
        "final": "Por los dos caminos llegas a la misma posición y terminas enrocado con tu casa c6-e6. Si después su caballo salta a e4 o d5, retira la dama a d8 y nunca comas. Ahí empieza el plan de medio juego.",
    },
}


def build(D):
    for key, mp in MAPAS.items():
        op = next(o for o in D["REP"] if o["key"] == key)
        out = json.loads(json.dumps(mp, ensure_ascii=False))
        for v in out["variantes"]:
            br = next(b for b in op["branches"] if b["id"] == v["rama"])
            b = chess.Board()
            for m in br["moves"][:v["plies"]]:
                b.push_san(m["n"])
            assert br["moves"][v["plies"] - 1]["n"] == v.pop("ultima"), (key, v["rama"])
            v["fen"] = b.fen()
            v.pop("plies")
            for a in v["flechas"]:
                chess.parse_square(a[0]); chess.parse_square(a[1]); assert a[2] in "gry"
        # el tronco es el comienzo de las dos ramas
        tr = out["tronco"]["jugadas"].replace(".", ". ").split()
        tr = [x for x in tr if not x[0].isdigit()]
        for v in out["variantes"]:
            br = next(b for b in op["branches"] if b["id"] == v["rama"])
            assert [m["n"] for m in br["moves"][:len(tr)]] == tr, (key, v["rama"], tr)
        assert "—" not in json.dumps(out, ensure_ascii=False)
        op["mapa"] = out


def main():
    D = datos.load_data(REPO)
    build(D)
    datos.write_data(D, REPO)
    print("listo: mapa en data/repertorio/londres.json y escandinava.json")


if __name__ == "__main__":
    main()
