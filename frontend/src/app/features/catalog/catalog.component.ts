import { Component, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { ActivatedRoute, Router } from '@angular/router';
import { Subject, catchError, combineLatest, of, startWith, switchMap, tap } from 'rxjs';
import { parseApiError } from '../../core/http/api-error';
import { BooksService, CatalogQuery } from '../../core/services/books.service';
import { Livro } from '../../core/models/livro.model';
import { BookCardComponent } from '../../shared/book-card/book-card.component';
import { BookGridSkeletonComponent } from '../../shared/skeletons/book-grid-skeleton.component';
import { EmptyStateComponent } from '../../shared/empty-state/empty-state.component';
import { PageHeaderComponent } from '../../shared/page-header/page-header.component';
import { PaginationComponent } from '../../shared/pagination/pagination.component';

const TIPO_LABEL = { todos: 'Busca', titulo: 'Título', autor: 'Autor' } as const;

@Component({
  selector: 'kg-catalog',
  imports: [BookCardComponent, BookGridSkeletonComponent, EmptyStateComponent, PageHeaderComponent, PaginationComponent],
  templateUrl: './catalog.component.html',
  styleUrl: './catalog.component.css',
})
export class CatalogComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly books = inject(BooksService);

  protected readonly pageSize = 12;
  protected readonly items = signal<Livro[]>([]);
  protected readonly total = signal(0);
  protected readonly page = signal(1);
  protected readonly loading = signal(true);
  protected readonly error = signal<string | null>(null);
  protected readonly q = signal('');
  protected readonly tipo = signal<'todos' | 'titulo' | 'autor'>('todos');

  protected readonly chipLabel = computed(() => `${TIPO_LABEL[this.tipo()]}: ${this.q()}`);
  protected readonly subtitle = computed(() => {
    if (this.loading() || this.error()) {
      return '';
    }
    const n = this.total();
    return `${n} ${n === 1 ? 'livro disponível' : 'livros disponíveis'}`;
  });

  private readonly reload$ = new Subject<void>();

  constructor() {
    combineLatest([this.route.queryParamMap, this.reload$.pipe(startWith(undefined))])
      .pipe(
        tap(([params]) => {
          const tipo = params.get('tipo');
          this.q.set((params.get('q') ?? '').trim());
          this.tipo.set(tipo === 'titulo' || tipo === 'autor' ? tipo : 'todos');
          this.page.set(Math.max(1, Number(params.get('page')) || 1));
          this.loading.set(true);
          this.error.set(null);
        }),
        switchMap(() =>
          this.books.list(this.buildQuery()).pipe(
            catchError((err: unknown) => {
              this.error.set(parseApiError(err).message);
              return of(null);
            }),
          ),
        ),
        takeUntilDestroyed(),
      )
      .subscribe((res) => {
        this.loading.set(false);
        this.items.set(res?.items ?? []);
        this.total.set(res?.total ?? 0);
      });
  }

  protected reload(): void {
    this.reload$.next();
  }

  protected clearFilters(): void {
    void this.router.navigate(['/']);
  }

  protected onPage(p: number): void {
    void this.router.navigate([], {
      relativeTo: this.route,
      queryParams: { page: p > 1 ? p : null },
      queryParamsHandling: 'merge',
    });
  }

  private buildQuery(): CatalogQuery {
    const base = { page: this.page(), pageSize: this.pageSize };
    const q = this.q();
    if (!q) {
      return base;
    }
    switch (this.tipo()) {
      case 'titulo':
        return { ...base, nome: q };
      case 'autor':
        return { ...base, autor: q };
      default:
        return { ...base, busca: q };
    }
  }
}
