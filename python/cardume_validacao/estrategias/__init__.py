"""Estrategias do estudo em lote (docs/pesquisa/2026-12-preregistro-lote.md).

Importar este pacote registra todas em lote.ESTRATEGIAS.
"""

from . import rompimentos  # noqa: F401  E1-E4, E8

try:  # os outros grupos entram conforme forem implementados
    from . import gaps_vwap  # noqa: F401  E5-E7, E9
except ImportError:
    pass
try:
    from . import indicadores  # noqa: F401  E10-E12
except ImportError:
    pass
