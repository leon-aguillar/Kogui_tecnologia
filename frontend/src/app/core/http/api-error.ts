import { HttpErrorResponse } from '@angular/common/http';

export interface ApiError {
  status: number;
  message: string;
  /** Erros por campo (422 do FastAPI), indexados pelo nome do campo. */
  fields: Record<string, string>;
}

const DEFAULT_MESSAGES: Record<number, string> = {
  0: 'Não foi possível conectar à API. Verifique sua conexão e tente novamente.',
  400: 'A requisição é inválida. Revise os dados e tente novamente.',
  401: 'Sessão expirada ou credenciais inválidas.',
  403: 'Você não tem permissão para realizar esta ação.',
  404: 'O recurso solicitado não foi encontrado.',
  409: 'Já existe um registro com esses dados.',
  422: 'Alguns dados são inválidos. Verifique os campos destacados.',
  500: 'Erro interno no servidor. Tente novamente em instantes.',
};

/** Traduz um item de erro de validacao do Pydantic (detail do 422) para portugues. */
function traduzirValidacao(item: { type?: string; msg?: unknown; ctx?: Record<string, unknown> }, campo: string): string {
  switch (item.type) {
    case 'missing':
      return 'Campo obrigatório.';
    case 'string_too_short': {
      const min = Number(item.ctx?.['min_length']);
      return min > 1 ? `Use pelo menos ${min} caracteres.` : 'Campo obrigatório.';
    }
    case 'string_too_long': {
      const max = Number(item.ctx?.['max_length']);
      return max ? `Use no máximo ${max} caracteres.` : 'Texto muito longo.';
    }
    case 'string_pattern_mismatch':
      if (campo === 'Email') {
        return 'Informe um e-mail válido.';
      }
      return ['Nome', 'Descricao', 'Login'].includes(campo) ? 'Campo obrigatório.' : 'Valor inválido.';
    case 'bool_parsing':
    case 'bool_type':
    case 'int_parsing':
    case 'json_invalid':
      return 'Valor inválido.';
    default:
      return typeof item.msg === 'string' ? item.msg : 'Valor inválido.';
  }
}

export function parseApiError(err: unknown): ApiError {
  if (!(err instanceof HttpErrorResponse)) {
    return { status: -1, message: 'Ocorreu um erro inesperado.', fields: {} };
  }

  const fields: Record<string, string> = {};
  let message =
    DEFAULT_MESSAGES[err.status] ??
    (err.status >= 500 ? DEFAULT_MESSAGES[500] : 'Ocorreu um erro inesperado.');

  const detail = err.error?.detail;
  if (typeof detail === 'string') {
    message = detail;
  } else if (Array.isArray(detail)) {
    const general: string[] = [];
    for (const item of detail) {
      const loc: unknown[] = Array.isArray(item?.loc) ? item.loc : [];
      const field = loc.length ? String(loc[loc.length - 1]) : '';
      const msg = traduzirValidacao(item ?? {}, field);
      if (field && field !== 'body') {
        fields[field] = msg;
      } else {
        general.push(msg);
      }
    }
    if (general.length) {
      message = general.join(' ');
    }
  } else if (typeof err.error?.message === 'string') {
    message = err.error.message;
  }

  return { status: err.status, message, fields };
}
