# =========================================================
# 3. ELIMINAR_HORRIBLES
# =========================================================

import re
import unicodedata
import pandas as pd

stopwords_es = {
    "y","e","de","del","la","el","los","las","lo","un","una","unos","unas",
    "que","en","por","con","sin","para","a","al","se","su","sus","como",
    "mas","no","si","ya","muy","tambien","porque","pues","quando","cuando",
    "donde","desde","hasta","esta","este","esto","fue","era","son",
    "vn","vna","dela","dello","dellos","desta","destos","deste","assi",
    "ansi","q","fe","fu"
}

def eliminar_horribles(df):
    df = df.copy()

    def _normalizar_txt(txt):
        if not isinstance(txt, str):
            return ""
        txt = unicodedata.normalize("NFKC", txt)
        txt = txt.replace("ſ", "s")
        txt = txt.replace("\n", " ")
        txt = re.sub(r"\s+", " ", txt).strip()
        return txt

    def _extraer_palabras(txt):
        return re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü]+", txt)

    def _metricas_texto(txt):
        txt_norm = _normalizar_txt(txt)
        total = len(txt_norm)

        if total == 0:
            return {
                "alpha_ratio": 0,
                "num_palabras": 0,
                "long_media": 0,
                "palabras_validas_ratio": 0,
                "simbolos_ratio": 1,
                "stop_ratio": 0,
                "ratio_lineas_cortas": 1
            }

        letras = len(re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü]", txt_norm))
        simbolos = len(re.findall(r"[^A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9\s]", txt_norm))
        palabras = _extraer_palabras(txt_norm)
        num_palabras = len(palabras)
        long_media = sum(len(p) for p in palabras) / num_palabras if num_palabras else 0

        palabras_validas = [p for p in palabras if 2 <= len(p) <= 20]
        palabras_validas_ratio = len(palabras_validas) / num_palabras if num_palabras else 0

        stop_count = sum(1 for p in palabras if p.lower() in stopwords_es)
        stop_ratio = stop_count / num_palabras if num_palabras else 0

        lineas = [l.strip() for l in txt.splitlines() if l.strip()] if isinstance(txt, str) else []
        ratio_lineas_cortas = sum(1 for l in lineas if len(l) <= 3) / len(lineas) if lineas else 0

        return {
            "alpha_ratio": letras / total,
            "num_palabras": num_palabras,
            "long_media": long_media,
            "palabras_validas_ratio": palabras_validas_ratio,
            "simbolos_ratio": simbolos / total,
            "stop_ratio": stop_ratio,
            "ratio_lineas_cortas": ratio_lineas_cortas
        }

    def _clasificar_texto(txt):
        if not isinstance(txt, str) or len(txt.strip()) == 0:
            return "horrible"

        m = _metricas_texto(txt)
        score = 0

        if m["alpha_ratio"] < 0.35:
            score += 3
        elif m["alpha_ratio"] < 0.45:
            score += 2

        if m["num_palabras"] < 4:
            score += 3
        elif m["num_palabras"] < 8:
            score += 1

        if m["long_media"] < 2.2:
            score += 2
        elif m["long_media"] < 2.8:
            score += 1

        if m["palabras_validas_ratio"] < 0.45:
            score += 3
        elif m["palabras_validas_ratio"] < 0.60:
            score += 1

        if m["simbolos_ratio"] > 0.40:
            score += 2
        elif m["simbolos_ratio"] > 0.25:
            score += 1

        if m["ratio_lineas_cortas"] > 0.60:
            score += 4
        elif m["ratio_lineas_cortas"] > 0.35:
            score += 2

        if m["stop_ratio"] > 0.08:
            score -= 1

        return "horrible" if score >= 5 else "conservar"

    df["_cat"] = df["text"].apply(_clasificar_texto)
    df = df[df["_cat"] != "horrible"].drop(columns=["_cat"]).reset_index(drop=True)

    return df