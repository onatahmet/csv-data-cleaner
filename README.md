# Data Cleaner

A Python tool that reads raw CSV files, cleans the data, and writes the result to a new CSV file.

## Project Structure

```
DATA_CLEANER/
├── data/
│   ├── raw/
│   │   └── data.csv           # Raw input data
│   └── processed/
│       └── temiz.csv          # Cleaned output data
├── logs/                      # Log files
├── src/
│   ├── __init__.py
│   ├── data_cleaner.py        # Main class
│   └── logging_config.py      # Logging configuration
├── test/
│   └── test_data_cleaner.py   # Unit tests
├── conftest.py
├── requirements.txt
└── README.md
```

## What It Does

Reads a CSV file row by row and applies the following cleaning operations:

| Column      | Operation                                      |
|-------------|------------------------------------------------|
| `ad`        | Strips leading/trailing quotes and whitespace  |
| `yas`       | Converts to `int`, empty values become `NULL`  |
| `maas`      | Converts to `float`, empty values become `NULL`|
| `sehir`     | Strips whitespace, empty values become `Bilinmiyor` |
| `departman` | Written as-is                                  |

## Installation

```bash
git clone https://github.com/yourusername/Data_Cleaner.git
cd Data_Cleaner
pip install -r requirements.txt
```

## Usage

```bash
python src/data_cleaner.py
```

Input and output file paths are configured inside `data_cleaner.py`:

```python
veri_isle = dataCleaner(
    dosya_adi="data/raw/data.csv",
    temiz_dosya_adi="data/processed/temiz.csv",
)
```

## Running Tests

```bash
pytest
```

Run with detailed output:

```bash
pytest -v
```

## Requirements

- Python 3.10+
- pytest