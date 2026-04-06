# =========================================================
# 1. NORMALIZAR
# =========================================================

import re
import unicodedata
import pandas as pd

def normalizar(df):
    df = df.copy()

    def _normalizar_txt(txt):
        if not isinstance(txt, str):
            return ""
        txt = unicodedata.normalize("NFKC", txt)
        txt = txt.replace("ſ", "s")
        txt = txt.replace("\n", " ")
        txt = re.sub(r"\s+", " ", txt).strip()
        return txt

    df["text"] = df["text"].apply(_normalizar_txt)
    return df