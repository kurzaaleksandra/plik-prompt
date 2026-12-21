"""Logika magazynu (Etap 1 z 3) - operacje w pamięci, bez zapisu na dysk."""

from datetime import date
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


def _na_timestamp(wartosc: date | pd.Timestamp | None) -> pd.Timestamp:
    """Zamienia datę na jednolity format pd.Timestamp bez godziny."""
    if wartosc is None:
        return pd.Timestamp(date.today()).normalize()
    return pd.Timestamp(wartosc).normalize()


def _waliduj_wejscie(nazwa: str, n: int) -> tuple[str, int]:
    """Sprawdza, czy nazwa nie jest pusta, a ilość jest dodatnią liczbą całkowitą."""
    czysta_nazwa = nazwa.strip()
    if not czysta_nazwa:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("Ilość musi być dodatnią liczbą całkowitą (min. 1).")
    return czysta_nazwa, n


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalną tabelę startową z kolumnami 'nazwa', 'liczba' i 'data'."""
    rng = random.Random(seed)
    dzis = _na_timestamp(date.today())
    stany = [rng.randint(3, 25) for _ in PRZYKLADOWE_TOWARY]
    # Daty początkowe z zakresu 3-14 dni wstecz, aby dzisiejsze operacje przedłużały linie
    daty = [dzis - pd.Timedelta(days=rng.randint(3, 14)) for _ in PRZYKLADOWE_TOWARY]
    return pd.DataFrame(
        {
            "nazwa": list(PRZYKLADOWE_TOWARY),
            "liczba": stany,
            "data": daty,
        }
    )


def generuj_historie(towary: pd.DataFrame) -> pd.DataFrame:
    """Tworzy początkową historię (2 punkty na towar), aby wykres liniowy był widoczny od startu."""
    wczoraj = _na_timestamp(date.today()) - pd.Timedelta(days=1)

    poczatek = towary[["data", "nazwa", "liczba"]].copy()
    stan_wczoraj = towary[["nazwa", "liczba"]].copy().assign(data=wczoraj)
    stan_wczoraj = stan_wczoraj[["data", "nazwa", "liczba"]]

    historia = pd.concat([poczatek, stan_wczoraj], ignore_index=True)
    historia = historia.drop_duplicates(subset=["data", "nazwa"], keep="last")
    return historia.sort_values(["data", "nazwa"], ignore_index=True)


def przyjecie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    data: date | pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dodaje nowy z datą; zwraca kopię DataFrame."""
    czysta_nazwa, ilosc = _waliduj_wejscie(nazwa, n)
    ts = _na_timestamp(data)
    nowy_df = df.copy()

    # Porównanie bez rozróżniania wielkości liter zapobiega duplikatom (np. "paleta eur")
    maska = nowy_df["nazwa"].str.lower() == czysta_nazwa.lower()

    if maska.any():
        aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
        nowy_df.loc[maska, "liczba"] = aktualny_stan + ilosc
        nowy_df.loc[maska, "data"] = ts
    else:
        nowy_wiersz = pd.DataFrame(
            {
                "nazwa": [czysta_nazwa],
                "liczba": [ilosc],
                "data": [ts],
            }
        )
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    data: date | pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Zmniejsza stan towaru (do min. 0, wiersz zostaje) i zapisuje datę; zwraca kopię DataFrame."""
    czysta_nazwa, ilosc = _waliduj_wejscie(nazwa, n)
    ts = _na_timestamp(data)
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
    nowy_df.loc[maska, "data"] = ts
    return nowy_df


def zaktualizuj_historie(
    historia: pd.DataFrame,
    towary: pd.DataFrame,
    nazwa: str,
    data: date | pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Zapisuje aktualny stan towaru dla wskazanej daty w historii (kopia DataFrame)."""
    czysta_nazwa = nazwa.strip()
    maska_towaru = towary["nazwa"].str.lower() == czysta_nazwa.lower()
    kanoniczna_nazwa = str(towary.loc[maska_towaru, "nazwa"].iloc[0])
    nowy_stan = int(towary.loc[maska_towaru, "liczba"].iloc[0])
    ts = _na_timestamp(data)

    nowa_historia = historia.copy()
    czy_juz_w_historii = (
        nowa_historia["nazwa"].str.lower() == kanoniczna_nazwa.lower()
    ).any()

    # Dla nowego towaru dodajemy stan 0 dzień wcześniej, aby od razu narysować linię
    if not czy_juz_w_historii:
        punkt_startowy = pd.DataFrame(
            {
                "data": [ts - pd.Timedelta(days=1)],
                "nazwa": [kanoniczna_nazwa],
                "liczba": [0],
            }
        )
        nowa_historia = pd.concat([nowa_historia, punkt_startowy], ignore_index=True)

    # Wiele operacji na tym samym towarze w jednym dniu aktualizuje stan końcowy dla tej daty
    do_zachowania = ~(
        (nowa_historia["nazwa"] == kanoniczna_nazwa)
        & (nowa_historia["data"] == ts)
    )
    nowa_historia = nowa_historia.loc[do_zachowania]

    nowy_wpis = pd.DataFrame(
        {
            "data": [ts],
            "nazwa": [kanoniczna_nazwa],
            "liczba": [nowy_stan],
        }
    )
    nowa_historia = pd.concat([nowa_historia, nowy_wpis], ignore_index=True)
    return nowa_historia.sort_values(["data", "nazwa"], ignore_index=True)
