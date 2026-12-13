#!/usr/bin/env bash
# Hər ekran görüntüsündə whoami, date və ID görünsün deyə: ./make_screens.sh <nömrə>
# Terminalda işlədin, sonra pəncərənin şəklini screenshots/ qovluğuna 01_...png kimi saxlayın.
ID=2026201151
hdr() { echo "ID: $ID"; echo -n "whoami: "; whoami; echo -n "date: "; date; echo "-----"; }
case "$1" in
  1) hdr; python3 01_explore.py $ID | head -70 ;;                          # shape/info/isna/value_counts
  2) hdr; python3 01_explore.py $ID | sed -n '70,140p' ;;                   # sample, şübhəli rəqəmlər
  3) hdr; python3 pipeline_pandas.py | sed -n '1,40p' ;;                    # cleaning_log + 6 ölçü + pivot
  4) hdr; cat cleaning_log.csv | cut -c1-120 ;;
  5) hdr; python3 pipeline_polars.py | head -12; echo ...; python3 pipeline_polars.py | tail -22 ;;  # eyni nəticə + benchmark
  6) hdr; head -c 2500 outputs/polars_explain.txt ;;
  7) hdr; git log --oneline | head -20 ;;
  *) echo "istifadə: ./make_screens.sh 1..7" ;;
esac
