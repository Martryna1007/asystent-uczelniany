# Asystent dokumentów uczelnianych

Lokalna aplikacja portfolio w Pythonie, która odpowiada po polsku na wybrane pytania o studia, terminy i świadczenia na Uniwersytecie Ekonomicznym w Katowicach. Odpowiedź zawiera cytat z PDF-u, numer strony oraz odnośnik do tej strony.

## Przykładowa odpowiedź

**Pytanie:** Ile semestrów trwa licencjat?

**Odpowiedź:** Studia licencjackie trwają 6 semestrów.

> licencjackie – 6 semestrów

[Regulamin studiów, strona 5](documents/studia.pdf#page=5)

## Uruchomienie

Wypakuj folder. W PowerShell, w katalogu zawierającym app.py, uruchom:

    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe app.py

Otwórz http://127.0.0.1:8000. Jeśli zamiast py masz polecenie python, użyj go do utworzenia środowiska. Po zainstalowaniu bibliotek aplikacja działa bez połączenia z internetem i bez klucza API.

## Jak powstaje odpowiedź

1. PyMuPDF odczytuje tekst trzech dołączonych dokumentów PDF z zachowaniem numerów stron.
2. Przy starcie aplikacja odnajduje i sprawdza każdy fragment dowodowy z topics.json. Wymaga jednego trafienia w odpowiednim dokumencie.
3. Reguły dopasowują znormalizowane słowa pytania do 15 tematów. Odpowiedź to przygotowana parafraza przypisana do zweryfikowanego cytatu.
4. Brak lub niejednoznaczność dopasowania daje komunikat „Nie znalazłam odpowiedzi w dokumentach”.

To prototyp ekstrakcyjny z kuratorowanym zakresem. Działa na uwzględnionych tematach i ich wariantach językowych. Formułuje odpowiedzi za pomocą reguł. Obsługa pytań spoza zestawu reguł może wymagać dodania nowego tematu, wzorca cytatu i testu. Numery stron oznaczają fizyczne strony PDF liczone od 1. Harmonogram i kwoty dotyczą roku akademickiego 2026/2027.

## Dokumenty

Plik sources.json zawiera oficjalne adresy UE w Katowicach. W podkatalogu documents znajdują się regulamin studiów, harmonogram 2026/2027 i zarządzenie nr 124/26 o wysokości stypendiów. Jest to utrwalony zestaw źródeł. Przy aktualizacji PDF-ów zweryfikuj odpowiedzi, wzorce cytatów i numery stron w testach.

## Testy

    .\.venv\Scripts\python.exe -m unittest -v

Zestaw questions.json obejmuje 20 pytań, w tym 15 z oczekiwaną odpowiedzią i 5 bez odpowiedzi. Testy sprawdzają także dokument, stronę i obecność zwróconego cytatu w oryginalnym PDF-ie.

