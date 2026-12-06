import { Component, computed, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { parseApiError } from '../../core/http/api-error';
import { FavoritesService } from '../../core/services/favorites.service';
import { Livro } from '../../core/models/livro.model';
import { BookCardComponent } from '../../shared/book-card/book-card.component';
import { BookGridSkeletonComponent } from '../../shared/skeletons/book-grid-skeleton.component';
import { EmptyStateComponent } from '../../shared/empty-state/empty-state.component';
import { PageHeaderComponent } from '../../shared/page-header/page-header.component';

@Component({
  selector: 'kg-favorites',
  imports: [RouterLink, BookCardComponent, BookGridSkeletonComponent, EmptyStateComponent, PageHeaderComponent],
  templateUrl: './favorites.component.html',
  styleUrl: './favorites.component.css',
})
export class FavoritesComponent {
  private readonly favorites = inject(FavoritesService);

  protected readonly loaded = signal<Livro[]>([]);
  protected readonly loading = signal(true);
  protected readonly error = signal<string | null>(null);

  /** Mostra apenas o que continua favoritado: a remoção some da tela de imediato. */
  protected readonly visible = computed(() => this.loaded().filter((l) => this.favorites.isFavorite(l.IDLivro)));
  protected readonly subtitle = computed(() => {
    if (this.loading() || this.error()) {
      return '';
    }
    const n = this.visible().length;
    return `${n} ${n === 1 ? 'livro favoritado' : 'livros favoritados'}`;
  });

  constructor() {
    this.fetch();
  }

  protected fetch(): void {
    this.loading.set(true);
    this.error.set(null);
    this.favorites.load().subscribe({
      next: (list) => {
        this.loaded.set(list);
        this.loading.set(false);
      },
      error: (err: unknown) => {
        this.error.set(parseApiError(err).message);
        this.loading.set(false);
      },
    });
  }
}
