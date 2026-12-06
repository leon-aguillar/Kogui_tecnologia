import { Component, computed, inject, input } from '@angular/core';
import { AuthService } from '../../core/auth/auth.service';
import { FavoritesService } from '../../core/services/favorites.service';

@Component({
  selector: 'kg-favorite-button',
  template: `
    @if (auth.role() === 'LEITOR') {
      <button type="button" class="kg-btn-fav" [class.is-active]="active()"
              [attr.aria-pressed]="active()" [attr.aria-label]="label()" [title]="label()" (click)="onClick($event)">
        <i class="bi" [class.bi-heart-fill]="active()" [class.bi-heart]="!active()" aria-hidden="true"></i>
      </button>
    }
  `,
})
export class FavoriteButtonComponent {
  protected readonly auth = inject(AuthService);
  private readonly favorites = inject(FavoritesService);

  readonly livroId = input.required<number>();
  readonly nome = input<string>('');

  readonly active = computed(() => this.favorites.isFavorite(this.livroId()));
  readonly label = computed(() =>
    this.active() ? `Remover ${this.nome() || 'livro'} dos favoritos` : `Favoritar ${this.nome() || 'livro'}`,
  );

  onClick(event: Event): void {
    event.preventDefault();
    event.stopPropagation();
    this.favorites.toggle(this.livroId());
  }
}
