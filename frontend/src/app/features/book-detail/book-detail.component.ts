import { Component, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { catchError, of, switchMap, tap } from 'rxjs';
import { parseApiError } from '../../core/http/api-error';
import { AuthService } from '../../core/auth/auth.service';
import { imageUrl, sortedImages } from '../../core/utils/book-utils';
import { BooksService } from '../../core/services/books.service';
import { FavoritesService } from '../../core/services/favorites.service';
import { ImagemLivro, Livro } from '../../core/models/livro.model';
import { EmptyStateComponent } from '../../shared/empty-state/empty-state.component';

@Component({
  selector: 'kg-book-detail',
  imports: [RouterLink, EmptyStateComponent],
  templateUrl: './book-detail.component.html',
  styleUrl: './book-detail.component.css',
})
export class BookDetailComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly books = inject(BooksService);
  private readonly favorites = inject(FavoritesService);
  protected readonly auth = inject(AuthService);
  protected readonly router = inject(Router);

  protected readonly livro = signal<Livro | null>(null);
  protected readonly loading = signal(true);
  protected readonly errorStatus = signal<number | null>(null);
  protected readonly errorMessage = signal('');
  protected readonly selected = signal(0);

  protected readonly images = computed(() => {
    const l = this.livro();
    return l ? sortedImages(l) : [];
  });
  protected readonly isFav = computed(() => {
    const l = this.livro();
    return !!l && this.favorites.isFavorite(l.IDLivro);
  });
  protected readonly canEdit = computed(() => {
    const u = this.auth.user();
    const l = this.livro();
    if (!u || !l) {
      return false;
    }
    return u.Perfil === 'BACKOFFICE' || (u.Perfil === 'ESCRITOR' && u.IDUsuario === l.IDUsuario);
  });
  protected readonly errorTitle = computed(() => {
    switch (this.errorStatus()) {
      case 404:
        return 'Livro não encontrado';
      case 403:
        return 'Acesso negado';
      default:
        return 'Não foi possível carregar o livro';
    }
  });

  constructor() {
    this.route.paramMap
      .pipe(
        tap(() => {
          this.loading.set(true);
          this.errorStatus.set(null);
          this.livro.set(null);
          this.selected.set(0);
        }),
        switchMap((params) => {
          const id = Number(params.get('id'));
          if (!Number.isInteger(id) || id <= 0) {
            this.errorStatus.set(404);
            this.errorMessage.set('O livro solicitado não existe.');
            return of(null);
          }
          return this.books.get(id).pipe(
            catchError((err: unknown) => {
              const e = parseApiError(err);
              this.errorStatus.set(e.status);
              this.errorMessage.set(e.message);
              return of(null);
            }),
          );
        }),
        takeUntilDestroyed(),
      )
      .subscribe((livro) => {
        this.livro.set(livro);
        this.loading.set(false);
      });
  }

  protected url(img: ImagemLivro): string {
    return imageUrl(img.Caminho);
  }

  protected toggleFav(l: Livro): void {
    this.favorites.toggle(l.IDLivro);
  }
}
