"""Interfejs Streamlit dla aplikacji magazynowej (Etap 1 z 3)."""

from datetime import date
import streamlit as st
from magazyn import (
    generuj_historie,
    generuj_towary,
    przyjecie,
    wydanie,
    zaktualizuj_historie,
)

st.set_page_config(page_title="Magazyn - Etap 1", layout="centered")
st.title("Magazyn opakowań i materiałów wysyłkowych")
st.caption("Etap 1 z 3: dane istnieją wyłącznie w pamięci sesji (bez plików i bazy danych).")

# Generowanie danych i historii zmian tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)
if "historia" not in st.session_state:
    st.session_state["historia"] = generuj_historie(st.session_state["towary"])

# Formularz grupuje pola i uruchamia logikę dopiero po kliknięciu przycisku
with st.form("formularz_operacji", clear_on_submit=False):
    nazwa_towaru = st.text_input("Towar", placeholder="np. Paleta EUR lub nowy towar")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    data_operacji = st.date_input("Data operacji", value=date.today())
    operacja = st.radio(
        "Przyjęcie / Wydanie",
        options=["Przyjęcie", "Wydanie"],
        horizontal=True,
    )
    zatwierdzono = st.form_submit_button("Wykonaj operację")

if zatwierdzono:
    try:
        if operacja == "Przyjęcie":
            nowe_towary = przyjecie(
                st.session_state["towary"], nazwa_towaru, int(ilosc), data_operacji
            )
            komunikat = f"Przyjęto: {nazwa_towaru.strip()} ({int(ilosc)} szt.)."
        else:
            nowe_towary = wydanie(
                st.session_state["towary"], nazwa_towaru, int(ilosc), data_operacji
            )
            komunikat = f"Wydano: {nazwa_towaru.strip()} ({int(ilosc)} szt.)."

        st.session_state["towary"] = nowe_towary
        st.session_state["historia"] = zaktualizuj_historie(
            st.session_state["historia"], nowe_towary, nazwa_towaru, data_operacji
        )
        st.success(komunikat)
    except ValueError as blad:
        st.error(str(blad))

# --- DODATKOWA FUNKCJA (przykładowa: wyszukiwarka po nazwie) ---
# Podmień ten fragment, jeśli Twoja tabela wymaga innej funkcji dodatkowej.
st.subheader("Aktualny stan magazynu")
fraza = st.text_input("Szukaj towaru po nazwie", placeholder="Wpisz fragment nazwy...")

widok_tabeli = st.session_state["towary"]
if fraza.strip():
    # regex=False zabezpiecza przed błędami przy wpisaniu znaków typu "(" czy "["
    maska_filtra = widok_tabeli["nazwa"].str.contains(
        fraza.strip(), case=False, regex=False
    )
    widok_tabeli = widok_tabeli.loc[maska_filtra]

st.dataframe(
    widok_tabeli,
    hide_index=True,
    column_config={
        "nazwa": "Nazwa",
        "liczba": "Liczba sztuk",
        "data": st.column_config.DateColumn("Data", format="YYYY-MM-DD"),
    },
)

if fraza.strip() and widok_tabeli.empty:
    st.info("Brak towarów pasujących do wpisanej frazy.")

# --- WYKRES LINIOWY ZAPASÓW W CZASIE ---
# Wykres korzysta z historii zmian zapisanej w pamięci sesji i aktualizuje się po każdej operacji.
st.subheader("Wykres zapasów w czasie")
widok_historii = st.session_state["historia"].loc[
    st.session_state["historia"]["nazwa"].isin(widok_tabeli["nazwa"])
]

if not widok_historii.empty:
    st.line_chart(
        widok_historii,
        x="data",
        y="liczba",
        color="nazwa",
        x_label="Data",
        y_label="Liczba sztuk",
    )
else:
    st.info("Brak danych do wyświetlenia na wykresie.")
else:
    st.info("Brak danych do wyświetlenia na wykresie.")
