"""06. EDA de la OBT base. Ejecutar desde la raíz del proyecto."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.eda import main

if __name__ == '__main__':
    main()
