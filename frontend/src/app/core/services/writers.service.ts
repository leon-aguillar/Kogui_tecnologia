import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Page } from '../models/pagina.model';
import { CadastroPayload, Usuario } from '../models/usuario.model';

@Injectable({ providedIn: 'root' })
export class WritersService {
  private readonly http = inject(HttpClient);
  private readonly api = environment.apiUrl;

  list(page: number, pageSize: number): Observable<Page<Usuario>> {
    const params = new HttpParams().set('page', page).set('page_size', pageSize);
    return this.http.get<Page<Usuario>>(`${this.api}/escritores`, { params });
  }

  create(payload: CadastroPayload): Observable<Usuario> {
    return this.http.post<Usuario>(`${this.api}/escritores`, payload);
  }
}
