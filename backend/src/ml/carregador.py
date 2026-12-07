"""Cache do modelo para evitar recarregamento a cada requisição."""

from dataclasses import dataclass, field
from threading import RLock

from src.domain.interfaces import ModeloPreditivo, RepositorioModelo


@dataclass
class CarregadorModeloCache:
    """Carrega o modelo uma vez e permite injetar um repositório nos testes."""

    repositorio: RepositorioModelo
    _modelo: ModeloPreditivo | None = field(default=None, init=False, repr=False)
    _lock: RLock = field(default_factory=RLock, init=False, repr=False)

    def obter(self) -> ModeloPreditivo:
        if self._modelo is None:
            with self._lock:
                if self._modelo is None:
                    self._modelo = self.repositorio.carregar()
        return self._modelo
