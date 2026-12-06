import { Component, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { Subject, catchError, debounceTime, of, startWith, switchMap, tap } from 'rxjs';
import { parseApiError } from '../../../core/http/api-error';
import { BooksService } from '../../../core/services/books.service';
import { Livro } from '../../../core/models/livro.model';
import { EmptyStateComponent } from '../../../shared/empty-state/empty-state.component';
import { ListSkeletonComponent } from '../../../shared/skeletons/list-skeleton.component';
import { PageHeaderComponent } from '../../../shared/page-header/page-header.component';
import { PaginationComponent } from '../../../shared/pagination/pagination.component';
import { BookTableComponent } from '../book-table/book-table.component';

type Status = 'todos' | 'disponivel' | 'indisponivel';

@Component({
  selector: 'kg-all-books',
  imports: [BookTableComponent, EmptyStateComponent, ListSkeletonComponent, PageHeaderComponent, PaginationComponent],
  templateUrl: './all-books.component.html',
  styleUrl: '../panel-page.css',
})
export class AllBooksComponent {
  private readonly books = inject(BooksService);

  protected readonly pageSize = 10;
  protected readonly items = signal<Livro[]>([]);
  protected readonly total = signal(0);
  protected readonly page = signal(1);
  protected readonly loading = signal(true);
  protected readonly error = signal<string | null>(null);
  protected readonly autor = signal('');
  protected readonly status = signal<Status>('todos');

  protected readonly hasFilters = computed(() => this.autor().trim() !== '' || this.status() !== 'todos');

  private readonly load$ = new Subject<void>();
  private readonly autorInput$ = new Subject<void>();

  constructor() {
    this.autorInput$.pipe(debounceTime(300), takeUntilDestroyed()).subscribe(() => this.load$.next());

    this.load$
      .pipe(
        startWith(undefined),
        tap(() => {
          this.loading.set(true);
          this.error.set(null);
        }),
        switchMap(() =>
          this.books
            .all({
              page: this.page(),
              pageSize: this.pageSize,
              autor: this.autor().trim() || undefined,
              disponivel: this.status() === 'todos' ? undefined : this.status() === 'disponivel',
            })
            .pipe(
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

  protected onAutor(value: string): void {
    this.autor.set(value);
    this.page.set(1);
    this.autorInput$.next();
  }

  protected onStatus(value: string): void {
    this.status.set(value === 'disponivel' || value === 'indisponivel' ? value : 'todos');
    this.page.set(1);
    this.load$.next();
  }

  protected clearFilters(): void {
    this.autor.set('');
    this.status.set('todos');
    this.page.set(1);
    this.load$.next();
  }

  protected reload(): void {
    this.load$.next();
  }

  protected onPage(p: number): void {
    this.page.set(p);
    this.load$.next();
  }

  protected onChanged(updated: Livro): void {
    this.items.update((list) => list.map((l) => (l.IDLivro === updated.IDLivro ? updated : l)));
  }
}
