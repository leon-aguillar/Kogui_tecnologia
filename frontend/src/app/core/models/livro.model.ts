export interface ImagemLivro {
  IDImagemLivro: number;
  IDLivro: number;
  Caminho: string;
  Ordem: number;
}

export interface Livro {
  IDLivro: number;
  Nome: string;
  Descricao: string;
  Disponivel: boolean;
  IDUsuario: number;
  AutorNome: string;
  Imagens: ImagemLivro[];
  CriadoEm: string;
  AtualizadoEm: string;
}

/** Minimo de imagens por livro (a validacao definitiva e da API). */
export const MIN_IMAGENS = 3;
