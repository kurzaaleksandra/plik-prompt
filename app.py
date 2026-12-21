"""Interfejs Streamlit dla aplikacji magazynowej (Etap 1 z 3)."""

import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(page_title="Magazyn - Etap 1", layout="centered")
st.title("Magazyn opakowań i materiałów wysyłkowych")
st.caption("Etap 1 z 3: dane istnieją wyłącznie w pamięci sesji (bez plików i bazy danych).")

# Generowanie danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz grupuje pola i uruchamia logikę dopiero po kliknięciu przycisku
with st.form("formularz_operacji", clear_on_submit=False):
    nazwa_towaru = st.text_input("Towar", placeholder="np. Paleta EUR lub nowy towar")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio(
        "Przyjęcie / Wydanie",
        options=["Przyjęcie", "Wydanie"],
        horizontal=True,
    )
    zatwierdzono = st.form_submit_button("Wykonaj operację")

if zatwierdzono:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Przyjęto: {nazwa_towaru.strip()} ({int(ilosc)} szt.).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Wydano: {nazwa_towaru.strip()} ({int(ilosc)} szt.).")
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

st.dataframe(widok_tabeli, hide_index=True)

if fraza.strip() and widok_tabeli.empty:
    st.info("Brak towarów pasujących do wpisanej frazy.")

# --- WYKRES ZAPASÓW ---
# Streamlit uruchamia skrypt od nowa po każdej operacji i wczytuje aktualny DataFrame,
# więc wykres odświeża się automatycznie razem z tabelą.
st.subheader("Wykres zapasów")
if not widok_tabeli.empty:
    st.bar_chart(
        widok_tabeli,
        x="nazwa",
        y="liczba",
        x_label="Towar",
        y_label="Liczba sztuk",
    )
else:
    st.info("Brak danych do wyświetlenia na wykresie.")
