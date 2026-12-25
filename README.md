# Canada & Ottawa-Gatineau Macro Dashboard / Tableau de bord macroéconomique

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## English

An interactive **bilingual (EN/FR)** macroeconomic dashboard analyzing **Canada and Ottawa-Gatineau** indicators from 2015 to 2024: CPI inflation, Bank of Canada (BoC) policy rates, real interest rates, a simplified **Taylor Rule**, an OLS **Phillips Curve**, and regional unemployment comparisons.

### Key Features
- **Bilingual UI (EN/FR)** — Toggle language instantly from the sidebar.
- **Interactive Plotly Visuals** — Inflation vs. policy rate, Real rate vs. Taylor Rule, Phillips Curve with OLS regression line (Canada or Ottawa-Gatineau), and regional unemployment gap.
- **Optional Live BoC Valet API Integration** — Attempts to fetch the latest Bank of Canada policy rate (`V39079`) with graceful fallback to the bundled dataset.
- **Automated Insights & CSV Export** — Generates 4 data-driven macroeconomic takeaways in EN or FR and lets you export filtered data.
- **CLI Brief Generator** — Generate clean Markdown, JSON, or table summaries straight from the terminal.

### Quick Start
```bash
git clone https://github.com/youcef-data/canada-econ-dashboard.git
cd canada-econ-dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Launch the interactive dashboard
streamlit run app.py

# Generate a CLI brief (EN or FR)
python -m src.cli --lang en --format markdown
python -m src.cli --lang fr --format json

# Run automated tests
pytest -v
```

### Project Structure
```text
canada-econ-dashboard/
├── app.py                      # Streamlit web application
├── data/
│   └── canada_ottawa_macro.csv # 2015–2024 monthly illustrative macro dataset (120 rows)
├── src/
│   ├── analytics.py            # Derived metrics, Taylor Rule, OLS Phillips Curve, insights
│   ├── cli.py                  # Command-line macroeconomic brief generator
│   ├── data_loader.py          # CSV validation + optional BoC Valet API fetcher
│   └── i18n.py                 # EN/FR translation dictionary
└── tests/
    └── test_dashboard.py       # Unit, CLI, and Streamlit AppTest suite
```

---

## Français

Un tableau de bord macroéconomique **interactif et bilingue (FR/EN)** analysant les indicateurs du **Canada et d'Ottawa-Gatineau** (2015–2024) : inflation IPC, taux directeur de la Banque du Canada (BdC), taux réel, **règle de Taylor**, **courbe de Phillips (MCO)** et chômage régional.

### Fonctionnalités principales
- **Interface bilingue (FR/EN)** — Changez la langue instantanément dans la barre latérale.
- **Graphiques Plotly interactifs** — Inflation vs taux directeur, taux réel vs règle de Taylor, courbe de Phillips avec régression MCO et comparaison du chômage Ottawa-Gatineau vs Canada.
- **API Banque du Canada (optionnelle)** — Récupération du dernier taux directeur (`V39079`) via l'API Valet avec repli automatique sur le jeu de données local.
- **Analyses automatisées & export CSV** — Génère 4 constats macroéconomiques chiffrés en FR ou EN.
- **Outil CLI** — Production de synthèses en Markdown, JSON ou tableau depuis le terminal.

### Lancement rapide
```bash
git clone https://github.com/youcef-data/canada-econ-dashboard.git
cd canada-econ-dashboard
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Note sur les données / Data Note
*The bundled monthly dataset (`data/canada_ottawa_macro.csv`) is realistic illustrative data reflecting 2015–2024 Canadian macroeconomic trends (pre-COVID stability, 2020 shock, 2022 inflation peak, 2022–2023 hiking cycle, and 2024 disinflation) for educational and portfolio purposes.*
