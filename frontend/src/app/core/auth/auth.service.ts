import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, tap } from 'rxjs';
import { environment } from '../../../environments/environment';
import { CadastroPayload, LoginResponse, Perfil, Usuario } from '../models/usuario.model';

const TOKEN_KEY = 'kg.token';
const USER_KEY = 'kg.user';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);
  private readonly api = environment.apiUrl;

  private readonly _token = signal<string | null>(null);
  private readonly _user = signal<Usuario | null>(null);

  readonly token = this._token.asReadonly();
  readonly user = this._user.asReadonly();
  readonly isAuthenticated = computed(() => !!this._token() && !!this._user());
  readonly role = computed<Perfil | null>(() => this._user()?.Perfil ?? null);

  constructor() {
    this.restore();
  }

  login(login: string, senha: string): Observable<LoginResponse> {
    return this.http
      .post<LoginResponse>(`${this.api}/auth/login`, { Login: login, Senha: senha })
      .pipe(tap((res) => this.persist(res)));
  }

  register(payload: CadastroPayload): Observable<Usuario> {
    return this.http.post<Usuario>(`${this.api}/auth/cadastro`, payload);
  }

  logout(navigate = true): void {
    this._token.set(null);
    this._user.set(null);
    this.storageRemove(TOKEN_KEY);
    this.storageRemove(USER_KEY);
    if (navigate) {
      void this.router.navigateByUrl('/');
    }
  }

  homeFor(role: Perfil | null): string {
    return role === 'ESCRITOR' || role === 'BACKOFFICE' ? '/painel' : '/';
  }

  private persist(res: LoginResponse): void {
    this._token.set(res.access_token);
    this._user.set(res.usuario);
    this.storageSet(TOKEN_KEY, res.access_token);
    this.storageSet(USER_KEY, JSON.stringify(res.usuario));
  }

  private restore(): void {
    const token = this.storageGet(TOKEN_KEY);
    const rawUser = this.storageGet(USER_KEY);
    if (!token || !rawUser || this.isExpired(token)) {
      this.storageRemove(TOKEN_KEY);
      this.storageRemove(USER_KEY);
      return;
    }
    try {
      this._user.set(JSON.parse(rawUser) as Usuario);
      this._token.set(token);
    } catch {
      this.storageRemove(TOKEN_KEY);
      this.storageRemove(USER_KEY);
    }
  }

  private isExpired(token: string): boolean {
    try {
      const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
      return typeof payload.exp === 'number' && payload.exp * 1000 <= Date.now();
    } catch {
      return false;
    }
  }

  private storageGet(key: string): string | null {
    try {
      return localStorage.getItem(key);
    } catch {
      return null;
    }
  }

  private storageSet(key: string, value: string): void {
    try {
      localStorage.setItem(key, value);
    } catch {
      /* armazenamento indisponível: sessão vale apenas até recarregar */
    }
  }

  private storageRemove(key: string): void {
    try {
      localStorage.removeItem(key);
    } catch {
      /* noop */
    }
  }
}
