import re
import pandas as pd
from collections import Counter

# Patrones ampliados para folio, página, capítulo, códigos tipo A-111 y "pp. 23"
patrones_referencias = {
    "folio": r"\b(?:f|fo|fol|folio|fl)[\.\-]?\s*\d+\b",   # f12, f-12, f. 12, fol. 23
    "pagina": r"\b(?:pag|pa|pg|pág|p|pagina|pgn)[\.\-]?\s*\d+\b",  # pag. 23, pág-45
    "capitulo": r"\b(?:cap|cáp|cp|capitulo|capit)[\.\-]?\s*\d+\b",
    "codigo": r"\b[A-Z]-\d+\b",   # referencias tipo A-111, B-23
    "pp": r"\bpp\.\s*\d+\b",      # pp. 23, pp. 45
}

def limpiar_pag_foliis(train):
    # --- 1. Diagnóstico inicial ---
    resultados = []
    for i, texto in enumerate(train["text"]):
        if not isinstance(texto, str):
            continue
        for nombre, patron in patrones_referencias.items():
            for match in re.finditer(patron, texto):
                resultados.append((i, nombre, match.group(), train.loc[i, "decade"]))

    conteo_total = Counter([tipo for _, tipo, _, _ in resultados])
    print("\nResumen total de referencias detectadas (ANTES):")
    for tipo, cant in conteo_total.items():
        print(f"{tipo}: {cant}")

    df = pd.DataFrame(resultados, columns=["fila", "tipo", "fragmento", "decada"])
    tabla = pd.crosstab(df["decada"], df["tipo"])
    print("\nTabla de referencias por década (ANTES):")
    print(tabla)

    # --- 2. Borrado de referencias ---
    def borrar_referencias(texto, fila):
        if not isinstance(texto, str):
            return texto
        for nombre, patron in patrones_referencias.items():
            matches = re.findall(patron, texto)
            if matches:
                # Ahora imprime el fragmento completo (ej. 'fol. 23', 'pp. 33')
                print(f"[Fila {fila}] borrado {nombre}: {matches}")
            texto = re.sub(patron, " ", texto, flags=re.IGNORECASE)
        return texto

    train = train.copy()
    train["text_clean"] = [
        borrar_referencias(txt, i) for i, txt in enumerate(train["text"])
    ]

    # --- 3. Diagnóstico después del borrado ---
    resultados_post = []
    for i, texto in enumerate(train["text_clean"]):
        if not isinstance(texto, str):
            continue
        for nombre, patron in patrones_referencias.items():
            for match in re.finditer(patron, texto):
                resultados_post.append((i, nombre, match.group(), train.loc[i, "decade"]))

    conteo_total_post = Counter([tipo for _, tipo, _, _ in resultados_post])
    print("\nResumen total de referencias detectadas (DESPUÉS):")
    for tipo, cant in conteo_total_post.items():
        print(f"{tipo}: {cant}")

    df_post = pd.DataFrame(resultados_post, columns=["fila", "tipo", "fragmento", "decada"])
    tabla_post = pd.crosstab(df_post["decada"], df_post["tipo"])
    print("\nTabla de referencias por década (DESPUÉS):")
    print(tabla_post)

    # --- 4. Crear un DataFrame nuevo separado con textos limpios ---
    df_limpio = train[["decade", "text_clean"]].copy()
    df_limpio.rename(columns={"text_clean": "text"}, inplace=True)

    print("\nPrimeras filas del DataFrame limpio:")
    print(df_limpio.head())

    return df_limpio


# Uso
train = pd.read_csv("data/train.csv")
df_limpio = limpiar_pag_foliis(train)
df_limpio.to_csv("train_clean.csv", index=False)