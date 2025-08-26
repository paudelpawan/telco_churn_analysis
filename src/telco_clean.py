# This script removes outer quotes and normalizes newlines to produce a clean UTF-8 CSV.

# clean_telco_csv.py
from pathlib import Path

src = Path("/Users/pawanpaudel/Desktop/DProject/Data Analytics/Telco.csv")
dst = Path("/Users/pawanpaudel/Desktop/DProject/Data Analytics/Telco_clean_utf8.csv")

# Read and drop BOM automatically (handles 'utf-8-sig' so you don't get stray characters)
text = src.read_text(encoding="utf-8-sig")

# Normalize newlines to \n
text = text.replace("\r\n", "\n").replace("\r", "\n")

# Remove a single pair of outer quotes on each line:  "a,b,c" -> a,b,c
lines = []
for line in text.split("\n"):
    if len(line) >= 2 and line.startswith('"') and line.endswith('"'):
        line = line[1:-1]
    lines.append(line)

clean = "\n".join(lines)

# Save as UTF‑8 (no BOM)
dst.write_text(clean, encoding="utf-8")
print(f"Wrote {dst.resolve()}")
