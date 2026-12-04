export type Perfil = 'LEITOR' | 'ESCRITOR' | 'BACKOFFICE';

export interface Usuario {
  IDUsuario: number;
  Nome: string;
  Email: string;
  Login: string;
  Perfil: Perfil;
  Ativo: boolean;
  CriadoEm: string;
}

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

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  usuario: Usuario;
}

export interface CadastroPayload {
  Nome: string;
  Email: string;
  Login: string;
  Senha: string;
}

export const MIN_IMAGENS = 3;
