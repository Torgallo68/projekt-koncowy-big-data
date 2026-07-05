# Projekt końcowy: Analiza danych pogodowych w Streamlit

To jest prosta aplikacja Streamlit do analizy pogody. Dane są pobierane z Open-Meteo, potem są czyszczone i przygotowywane do dalszej analizy.

# Dane i obróbka

Źródłem danych jest publiczne API Open-Meteo. W pliku [data_loader.py] pobieram dane dla kilku miast w Polsce i zamieniam je do DataFrame. Potem usuwam skrajne wartości metodą 3 sigma, uzupełniam braki interpolacją i dodaję pomocnicze kolumny, np. dzień tygodnia, porę dnia i klasyfikację komfortu termicznego. Dzięki temu dane są już lepiej przygotowane do analizy, a nie są tylko surowym zrzutem z API.

# Ekran startowy [home.py]
Na tej stronie widać krótki opis projektu, podstawowe wskaźniki i kafelki z ekstremami pogodowymi, czyli np. najwyższą i najniższą temperaturę. Na dole jest też mały podgląd danych w tabeli, żeby od razu było widać jak wygląda cały zbiór.

# Analiza wykresów [analiza.py]
Na tej stronie są filtry w panelu bocznym. Można wybrać miasto, ustawić zakres dat suwakiem, ustawić zakres temperatur suwakiem i wybrać pory dnia przez multiselect. Później pokazują się wykresy: linia temperatury w czasie, słupki opadów po dniach tygodnia, wykres punktowy temperatury i wilgotności, boxplot prędkości wiatru oraz wykres kołowy komfortu termicznego. Dzięki temu da się szybko porównać pogodę w różnych warunkach i wyłapać zależności.

# Mapa temperatur [mapa.py]
Tutaj nad mapą można wybrać jeden z dwóch widoków, a wtedy zmieniają się kontrolki po lewej stronie. W trybie średnich temperatur jest suwak zakresu dat i radio z porą dnia, więc można sprawdzić, średnią temperaturę z danego okresu. W trybie komfortu termicznego jest suwak konkretnego dnia i suwak godziny, więc można zobaczyć dokładny stan pogody w jednym momencie.

# Start aplikacji [app.py]
Plik [app.py] uruchamia nawigację między ekranem startowym, analizą wykresów i mapą temperatur. To on spina całą aplikację i decyduje, która strona ma się pokazać użytkownikowi.

# Uruchomienie

```bash
uv run streamlit run app.py
```
