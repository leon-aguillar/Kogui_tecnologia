import { HttpClient } from '@angular/common/http';
import { Injectable, effect, inject, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';
import { environment } from '../../../environments/environment';
import { parseApiError } from '../http/api-error';
import { AuthService } from '../auth/auth.service';
import { Livro } from '../models/livro.model';
import { ToastService } from '../feedback/toast.service';

@Injectable({ providedIn: 'root' })
export class FavoritesService {
  private readonly http = inject(HttpClient);
  private readonly auth = inject(AuthService);
  private readonly toast = inject(ToastService);
  private readonly api = environment.apiUrl;

  private readonly _ids = signal<ReadonlySet<number>>(new Set());
  private readonly pending = new Set<number>();

  readonly ids = this._ids.asReadonly();

  constructor() {
    effect(() => {
      if (this.auth.role() === 'LEITOR') {
        this.load().subscribe({ error: () => undefined });
      } else {
        this._ids.set(new Set());
      }
    });
  }

  isFavorite(id: number): boolean {
    return this._ids().has(id);
  }

  load(): Observable<Livro[]> {
    return this.http
      .get<Livro[]>(`${this.api}/favoritos`)
      .pipe(tap((list) => this._ids.set(new Set(list.map((l) => l.IDLivro)))));
  }

  /** Alterna o favorito com atualização otimista e rollback em caso de erro. */
  toggle(id: number): void {
    if (this.pending.has(id)) {
      return;
    }
    this.pending.add(id);
    const wasFavorite = this.isFavorite(id);
    this.setLocal(id, !wasFavorite);

    const url = `${this.api}/favoritos/${id}`;
    const request = wasFavorite ? this.http.delete<void>(url) : this.http.put<void>(url, null);
    request.subscribe({
      next: () => {
        this.pending.delete(id);
        this.toast.success(wasFavorite ? 'Removido dos favoritos.' : 'Adicionado aos favoritos.');
      },
      error: (err: unknown) => {
        this.pending.delete(id);
        this.setLocal(id, wasFavorite);
        this.toast.error(parseApiError(err).message);
      },
    });
  }

  private setLocal(id: number, favorite: boolean): void {
    this._ids.update((current) => {
      const next = new Set(current);
      if (favorite) {
        next.add(id);
      } else {
        next.delete(id);
      }
      return next;
    });
  }
}
