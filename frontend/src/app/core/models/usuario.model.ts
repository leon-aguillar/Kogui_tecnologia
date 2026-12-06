/** Perfis de usuario (PerfilUsuario do UML). */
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

export interface LoginResponse {
  access_token: string;
  token_type: string;
  usuario: Usuario;
}

/** Corpo de POST /auth/cadastro e de POST /escritores. */
export interface CadastroPayload {
  Nome: string;
  Email: string;
  Login: string;
  Senha: string;
}
