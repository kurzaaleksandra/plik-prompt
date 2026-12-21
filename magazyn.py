"""Logika magazynu (Etap 1 z 3) - operacje w pamięci, bez zapisu na dysk."""

import random
import pandas as pd

# Przykładowy wariant: magazyn opakowań i materiałów wysyłkowych.
# Podmień poniższą listę na 6-8 towarów ze swojego wariantu z tabeli.
PRZYKLADOWE_TOWARY: list[str] = [
    "Paleta EUR",
    "Karton klapowy A4",
    "Folia stretch",
    "Taśma pakowa",
    "Folia bąbelkowa",
    "Przekładka tekturowa",
    "Etykieta termiczna",
]


def _waliduj_wejscie(nazwa: str, n: int) -> tuple[str, int]:
    """Sprawdza, czy nazwa nie jest pusta, a ilość jest dodatnią liczbą całkowitą."""
    czysta_nazwa = nazwa.strip()
    if not czysta_nazwa:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("Ilość musi być dodatnią liczbą całkowitą (min. 1).")
    return czysta_nazwa, n


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalną tabelę startową z kolumnami 'nazwa' i 'liczba'."""
    rng = random.Random(seed)
    stany = [rng.randint(3, 25) for _ in PRZYKLADOWE_TOWARY]
    return pd.DataFrame(
        {
            "nazwa": list(PRZYKLADOWE_TOWARY),
            "liczba": stany,
        }
    )


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dodaje nowy; zwraca kopię DataFrame."""
    czysta_nazwa, ilosc = _waliduj_wejscie(nazwa, n)
    nowy_df = df.copy()

    # Porównanie bez rozróżniania wielkości liter zapobiega duplikatom (np. "paleta eur")
    maska = nowy_df["nazwa"].str.lower() == czysta_nazwa.lower()

    if maska.any():
        aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
        nowy_df.loc[maska, "liczba"] = aktualny_stan + ilosc
    else:
        nowy_wiersz = pd.DataFrame(
            {
                "nazwa": [czysta_nazwa],
                "liczba": [ilosc],
            }
        )
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru (do min. 0, wiersz zostaje); zwraca kopię DataFrame."""
    czysta_nazwa, ilosc = _waliduj_wejscie(nazwa, n)
    nowy_df = df.copy()

    maska = nowy_df["nazwa"].str.lower() == czysta_nazwa.lower()

    if not maska.any():
        raise ValueError(f"Brak towaru '{czysta_nazwa}' w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if ilosc > aktualny_stan:
        raise ValueError(
            f"Za mało towaru '{czysta_nazwa}'. Dostępne: {aktualny_stan} szt., żądano: {ilosc} szt."
        )

    # Gdy wynik wynosi 0, wiersz pozostaje w tabeli
    nowy_df.loc[maska, "liczba"] = aktualny_stan - ilosc
    return nowy_df
