import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Livro } from '../models/livro.model';
import { Page } from '../models/pagina.model';

export interface CatalogQuery {
  page: number;
  pageSize: number;
  /** Filtro por nome do livro. */
  nome?: string;
  /** Filtro por autor. */
  autor?: string;
  /** Busca geral (nome OU autor). */
  busca?: string;
}

export interface PanelQuery {
  page: number;
  pageSize: number;
  autor?: string;
  disponivel?: boolean;
}

@Injectable({ providedIn: 'root' })
export class BooksService {
  private readonly http = inject(HttpClient);
  private readonly api = environment.apiUrl;

  list(q: CatalogQuery): Observable<Page<Livro>> {
    return this.http.get<Page<Livro>>(`${this.api}/livros`, {
      params: this.params({ page: q.page, page_size: q.pageSize, nome: q.nome, autor: q.autor, busca: q.busca }),
    });
  }

  get(id: number): Observable<Livro> {
    return this.http.get<Livro>(`${this.api}/livros/${id}`);
  }

  /** Livros do escritor autenticado (inclui indisponíveis). */
  mine(page: number, pageSize: number): Observable<Page<Livro>> {
    return this.http.get<Page<Livro>>(`${this.api}/meus-livros`, {
      params: this.params({ page, page_size: pageSize }),
    });
  }

  /** Todas as publicações da plataforma (BackOffice). */
  all(q: PanelQuery): Observable<Page<Livro>> {
    return this.http.get<Page<Livro>>(`${this.api}/publicacoes`, {
      params: this.params({ page: q.page, page_size: q.pageSize, autor: q.autor, disponivel: q.disponivel }),
    });
  }

  create(body: FormData): Observable<Livro> {
    return this.http.post<Livro>(`${this.api}/livros`, body);
  }

  update(id: number, body: FormData): Observable<Livro> {
    return this.http.put<Livro>(`${this.api}/livros/${id}`, body);
  }

  setVisibility(id: number, disponivel: boolean): Observable<Livro> {
    return this.http.patch<Livro>(`${this.api}/livros/${id}/visibilidade`, { Disponivel: disponivel });
  }

  private params(values: Record<string, string | number | boolean | undefined>): HttpParams {
    let params = new HttpParams();
    for (const [key, value] of Object.entries(values)) {
      if (value !== undefined && value !== '') {
        params = params.set(key, String(value));
      }
    }
    return params;
  }
}
