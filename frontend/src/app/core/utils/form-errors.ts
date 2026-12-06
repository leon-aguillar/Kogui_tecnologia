import { AbstractControl } from '@angular/forms';

/** Mesmo criterio de e-mail da API (algo@dominio.ext). Tolera espacos nas pontas, que o envio remove. */
export const REGEX_EMAIL = /^\s*[^@\s]+@[^@\s]+\.[^@\s]+\s*$/;

/** Limites iguais aos da API (colunas do banco e regras dos schemas). */
export const LIMITES = {
  Nome: 150,
  Email: 255,
  Login: 50,
  SenhaMin: 6,
  SenhaMax: 128,
  NomeLivro: 255,
} as const;

/** Mensagem em portugues para o primeiro erro de um controle de formulario. */
export function mensagemDeErro(controle: AbstractControl, obrigatorio: string): string {
  const erros = controle.errors;
  if (!erros) {
    return '';
  }
  if (erros['minlength']) {
    return `Use pelo menos ${erros['minlength'].requiredLength} caracteres.`;
  }
  if (erros['maxlength']) {
    return `Use no máximo ${erros['maxlength'].requiredLength} caracteres.`;
  }
  if (erros['pattern'] && String(erros['pattern'].requiredPattern).includes('@')) {
    return 'Informe um e-mail válido.';
  }
  return obrigatorio; // required ou texto so com espacos
}
