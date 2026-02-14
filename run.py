import sys
import os

# Agrega la raíz del proyecto al sys.path para que Python encuentre el módulo 'src'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.main import main

if __name__ == "__main__":
    main()
