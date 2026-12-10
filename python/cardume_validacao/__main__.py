import sys

from .cli import main

# A guarda e necessaria no Windows: os processos do estudo de fluxo reimportam este modulo.
if __name__ == "__main__":
    sys.exit(main())
