import { Component, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { RouterLink } from '@angular/router';
import { Subject, catchError, of, startWith, switchMap, tap } from 'rxjs';
import { parseApiError } from '../../../core/http/api-error';
import { BooksService } from '../../../core/services/books.service';
import { Livro } from '../../../core/models/livro.model';
import { EmptyStateComponent } from '../../../shared/empty-state/empty-state.component';
import { ListSkeletonComponent } from '../../../shared/skeletons/list-skeleton.component';
import { PageHeaderComponent } from '../../../shared/page-header/page-header.component';
import { PaginationComponent } from '../../../shared/pagination/pagination.component';
import { BookTableComponent } from '../book-table/book-table.component';

@Component({
  selector: 'kg-my-books',
  imports: [RouterLink, BookTableComponent, EmptyStateComponent, ListSkeletonComponent, PageHeaderComponent, PaginationComponent],
  templateUrl: './my-books.component.html',
  styleUrl: '../panel-page.css',
})
export class MyBooksComponent {
  private readonly books = inject(BooksService);

  protected readonly pageSize = 10;
  protected readonly items = signal<Livro[]>([]);
  protected readonly total = signal(0);
  protected readonly page = signal(1);
  protected readonly loading = signal(true);
  protected readonly error = signal<string | null>(null);

  private readonly load$ = new Subject<void>();

  constructor() {
    this.load$
      .pipe(
        startWith(undefined),
        tap(() => {
          this.loading.set(true);
          this.error.set(null);
        }),
        switchMap(() =>
          this.books.mine(this.page(), this.pageSize).pipe(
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
