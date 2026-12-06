import { Component, ElementRef, computed, inject, signal, viewChild } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router } from '@angular/router';
import { Observable, Subject, catchError, debounceTime, filter, map, of, startWith, switchMap, tap } from 'rxjs';
import { BooksService, CatalogQuery } from '../../core/services/books.service';

export type SearchType = 'todos' | 'titulo' | 'autor';

interface Suggestion {
  kind: 'livro' | 'autor';
  text: string;
  sub: string;
}

const MIN_CHARS = 2;
const PLACEHOLDERS: Record<SearchType, string> = {
  todos: 'Buscar por título ou autor',
  titulo: 'Buscar por título',
  autor: 'Buscar por autor',
};

@Component({
  selector: 'kg-search-box',
  templateUrl: './search-box.component.html',
  styleUrl: './search-box.component.css',
})
export class SearchBoxComponent {
  private readonly router = inject(Router);
  private readonly books = inject(BooksService);
  private readonly field = viewChild<ElementRef<HTMLInputElement>>('field');

  readonly tipo = signal<SearchType>('todos');
  readonly query = signal('');
  readonly suggestions = signal<Suggestion[]>([]);
  readonly open = signal(false);
  readonly loading = signal(false);
  readonly active = signal(-1);

  readonly placeholder = computed(() => PLACEHOLDERS[this.tipo()]);
  readonly showList = computed(() => this.open() && this.query().trim().length >= MIN_CHARS);

  private readonly input$ = new Subject<{ q: string; tipo: SearchType }>();

  constructor() {
    this.router.events
      .pipe(
        filter((e) => e instanceof NavigationEnd),
        startWith(null),
        takeUntilDestroyed(),
      )
      .subscribe(() => this.syncFromUrl());

    this.input$
      .pipe(
        debounceTime(250),
        tap(({ q }) => {
          if (q.length < MIN_CHARS) {
            this.suggestions.set([]);
            this.loading.set(false);
          }
        }),
        filter(({ q }) => q.length >= MIN_CHARS),
        tap(() => this.loading.set(true)),
        switchMap(({ q, tipo }) => this.fetch(q, tipo).pipe(catchError(() => of<Suggestion[]>([])))),
        takeUntilDestroyed(),
      )
      .subscribe((list) => {
        this.suggestions.set(list);
        this.active.set(-1);
        this.loading.set(false);
      });
  }

  onInput(value: string): void {
    this.query.set(value);
    this.open.set(true);
    this.active.set(-1);
    const q = value.trim();
    if (q.length < MIN_CHARS) {
      this.suggestions.set([]);
    }
    this.input$.next({ q, tipo: this.tipo() });
  }

  onTipo(value: string): void {
    const tipo: SearchType = value === 'titulo' || value === 'autor' ? value : 'todos';
    this.tipo.set(tipo);
    const q = this.query().trim();
    if (q.length >= MIN_CHARS) {
      this.input$.next({ q, tipo });
    }
  }

  onFocus(): void {
    if (this.query().trim().length >= MIN_CHARS) {
      this.open.set(true);
    }
  }

  onKeydown(event: KeyboardEvent): void {
    const total = this.suggestions().length;
    switch (event.key) {
      case 'ArrowDown':
        event.preventDefault();
        this.open.set(true);
        if (total) {
          this.active.set((this.active() + 1) % total);
        }
        break;
      case 'ArrowUp':
        event.preventDefault();
        if (total) {
          this.active.set(this.active() <= 0 ? total - 1 : this.active() - 1);
        }
        break;
      case 'Escape':
        this.open.set(false);
        this.active.set(-1);
        break;
    }
  }

  onSubmit(event: Event): void {
    event.preventDefault();
    const item = this.suggestions()[this.active()];
    if (this.showList() && item) {
      this.select(item);
    } else {
      this.apply();
    }
  }

  select(item: Suggestion): void {
    this.query.set(item.text);
    this.tipo.set(item.kind === 'livro' ? 'titulo' : 'autor');
    this.apply();
  }

  clear(): void {
    this.query.set('');
    this.suggestions.set([]);
    this.open.set(false);
    this.field()?.nativeElement.focus();
    if (this.router.parseUrl(this.router.url).queryParams['q']) {
      void this.router.navigate(['/']);
    }
  }

  private apply(): void {
    this.open.set(false);
    this.active.set(-1);
    const q = this.query().trim();
    void this.router.navigate(['/'], { queryParams: q ? { q, tipo: this.tipo() } : {} });
  }

  private syncFromUrl(): void {
    const tree = this.router.parseUrl(this.router.url);
    const segments = tree.root.children['primary']?.segments ?? [];
    if (segments.length === 0) {
      const tipo = tree.queryParams['tipo'];
      this.query.set(tree.queryParams['q'] ?? '');
      this.tipo.set(tipo === 'titulo' || tipo === 'autor' ? tipo : 'todos');
    } else {
      this.query.set('');
      this.tipo.set('todos');
    }
    this.open.set(false);
  }

  private fetch(q: string, tipo: SearchType): Observable<Suggestion[]> {
    const needle = q.toLowerCase();
    const base = { page: 1, pageSize: tipo === 'autor' ? 20 : 8 };
    const query: CatalogQuery =
      tipo === 'titulo' ? { ...base, nome: q } : tipo === 'autor' ? { ...base, autor: q } : { ...base, busca: q };

    return this.books.list(query).pipe(
      map((res) => {
        const out: Suggestion[] = [];
        if (tipo !== 'autor') {
          for (const b of res.items.slice(0, 5)) {
            out.push({ kind: 'livro', text: b.Nome, sub: `por ${b.AutorNome}` });
          }
        }
        if (tipo !== 'titulo') {
          const maxAuthors = tipo === 'autor' ? 5 : 3;
          const seen = new Set<string>();
          for (const b of res.items) {
            if (seen.size >= maxAuthors) {
              break;
            }
            if (b.AutorNome.toLowerCase().includes(needle) && !seen.has(b.AutorNome)) {
              seen.add(b.AutorNome);
              out.push({ kind: 'autor', text: b.AutorNome, sub: 'Autor' });
            }
          }
        }
        return out;
      }),
    );
  }
}
