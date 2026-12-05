"""Le `page` e `page_size` da query string com limites (page_size padrao 12, maximo 50)."""
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Query

PAGE_SIZE_PADRAO = 12
PAGE_SIZE_MAXIMO = 50


@dataclass(frozen=True)
class Paginacao:
    page: int
    page_size: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


def obter_paginacao(
    page: Annotated[int, Query(ge=1, description="Página (começa em 1)")] = 1,
    page_size: Annotated[
        int, Query(ge=1, le=PAGE_SIZE_MAXIMO, description="Itens por página (máximo 50)")
    ] = PAGE_SIZE_PADRAO,
) -> Paginacao:
    return Paginacao(page=page, page_size=page_size)


# Uso nos routers: `paginacao: PaginacaoDep`
PaginacaoDep = Annotated[Paginacao, Depends(obter_paginacao)]
