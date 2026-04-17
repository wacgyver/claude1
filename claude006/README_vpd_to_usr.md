# VPD to USR

Liten førsteversjon for å konvertere Valeport MiniCTD rådata (`.vpd`) til iSURVEY-profil (`.usr`).

## Start her

- Apne `start.html` for en enkel oversikt med alle innganger:
  - ren browser (`vpd_tool.html`)
  - Streamlit web-app
  - CLI/batch

## Kjøring

```bash
python vpd_to_usr.py "20260304  2100_M-PLCS-01484/DATA_20260304_000019.vpd" -o "20260304  2100_M-PLCS-01484/GENERATED_SVP.usr"
```

## Batch-prosessering

Prosesser alle `.vpd` i en mappe:

```bash
python vpd_to_usr.py --batch-dir "20260304  2100_M-PLCS-01484" --match-existing
```

Hvis du også vil ha PDF for hver fil:

```bash
python vpd_to_usr.py --batch-dir "20260304  2100_M-PLCS-01484" --match-existing --report-pdf "dummy.pdf"
```

I batch ignoreres filnavnet i `--report-pdf`, og hver input får:

- `<filnavn>_SVP.usr`
- `<filnavn>_SVP_QA.pdf` (når `--report-pdf` er satt)

## Viktige parametere

- `--conductivity-threshold` (default `20.0`): skiller sjøvann fra overflate/ferskvann.
- `--min-depth` (default `1.0`): fjerner de grunneste punktene.
- `--interval` (default `0.75`): minimum dybdeavstand mellom punkter i output.

Eksempel med finjustering:

```bash
python vpd_to_usr.py "20260304  2100_M-PLCS-01484/DATA_20260304_000019.vpd" -o "20260304  2100_M-PLCS-01484/GENERATED_SVP.usr" --interval 0.70 --min-depth 1.2
```

## Match mot eksisterende output

For å etterligne eksisterende `.usr`-stil i prosjektet:

```bash
python vpd_to_usr.py "20260304  2100_M-PLCS-01484/DATA_20260304_000019.vpd" -o "20260304  2100_M-PLCS-01484/GENERATED_SVP_match.usr" --match-existing
```

Dette preset-et:

- bruker `Pressure`-kolonnen for dybde
- bruker faktor `0.991` (pressure -> depth)
- setter `min-depth` til `1.2` hvis du ikke har satt den selv
- fjerner de siste `0.8 m` ved maksimumsdybde for bedre match av punktutvalg

Du kan også styre dette manuelt:

```bash
python vpd_to_usr.py "input.vpd" --use-pressure-depth --pressure-to-depth-factor 0.991
```

## UNESCO/TEOS-10 dybde

For fysikalsk korrekt trykk -> dybde-konvertering (med latitude):

```bash
pip install gsw
python vpd_to_usr.py "input.vpd" -o "output.usr" --use-unesco-depth --latitude 60.4
```

Notater:

- `Pressure` i `.vpd` behandles som dbar i UNESCO-beregningen.
- `--match-existing` er fortsatt legacy-kompatibel modus for å ligge tett på eksisterende prosjektoutput.
- Hvis `gsw` ikke er installert, får du tydelig feilmelding med installasjonskommando.

## PDF QA-rapport

Lag en enkel 1-sides PDF med SV-profil og metadata:

```bash
pip install matplotlib
python vpd_to_usr.py "20260304  2100_M-PLCS-01484/DATA_20260304_000019.vpd" -o "20260304  2100_M-PLCS-01484/GENERATED_SVP_match.usr" --match-existing --report-pdf "20260304  2100_M-PLCS-01484/GENERATED_SVP_QA.pdf"
```

Rapporten inneholder:

- plot av sound velocity mot dybde
- input/output filnavn
- timestamp/instrument/serial (når tilgjengelig i `.vpd`)
- dybde- og SV-område
- valgt dybdemodus (legacy, pressure-faktor eller UNESCO)

## Web frontend (manuell)

Installer dependencies:

```bash
pip install -r requirements.txt
```

Start app:

```bash
streamlit run web_app.py
```

Web-appen lar deg:

- laste opp `.vpd`
- velge prosesseringsparametere (inkl. match/UNESCO)
- laste ned generert `.usr`
- laste ned QA PDF

## Ren HTML (uten Python-kjøring)

Hvis du vil kjore helt uten backend lokalt, bruk:

- `vpd_tool.html`

Denne kan apnes direkte i nettleser med dobbelklikk og gir:

- opplasting av `.vpd`
- graf i browser
- eksport av `.usr`
- "Skriv ut / lagre PDF" fra browser

Merk:

- HTML-versjonen bruker forenklet browser-logikk (legacy/match-lignende).
- For UNESCO/TEOS-10 og full batch anbefales fortsatt Python-scriptet.

## Hva skriptet gjør

1. Leser `[Data]`-blokken i `.vpd`.
2. Filtrerer på konduktivitet for å finne sjøvannssegment.
3. Velger nedkastet fram til første maksimumsdybde.
4. Fjerner små bakoverhopp i dybde (sensorstøy).
5. Tynner punkter basert på dybdeintervall.
6. Skriver `.usr` med format:
   - første linje: `iSURVEY 18991230_0000`
   - deretter `depth,sound_velocity`
