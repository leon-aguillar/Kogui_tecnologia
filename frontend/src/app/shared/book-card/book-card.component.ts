import { Component, computed, input } from '@angular/core';
import { RouterLink } from '@angular/router';
import { coverUrl } from '../../core/utils/book-utils';
import { Livro } from '../../core/models/livro.model';
import { FavoriteButtonComponent } from '../favorite-button/favorite-button.component';

@Component({
  selector: 'kg-book-card',
  imports: [RouterLink, FavoriteButtonComponent],
  template: `
    <article class="kg-book-card">
      <div class="kg-book-cover-wrap">
        <a [routerLink]="['/livros', livro().IDLivro]" tabindex="-1" class="cover-link">
          @if (cover(); as src) {
            <img class="kg-book-cover" [src]="src" [alt]="'Capa do livro ' + livro().Nome" loading="lazy">
          } @else {
            <span class="placeholder"><i class="bi bi-book" aria-hidden="true"></i></span>
          }
        </a>
        <div class="fav-pos">
          <kg-favorite-button [livroId]="livro().IDLivro" [nome]="livro().Nome" />
        </div>
      </div>
      <div class="kg-book-body">
        <h2 class="kg-book-title">
          <a class="title-link" [routerLink]="['/livros', livro().IDLivro]">{{ livro().Nome }}</a>
        </h2>
        <span class="kg-book-author">por {{ livro().AutorNome }}</span>
        @if (livro().Descricao) {
          <p class="desc">{{ livro().Descricao }}</p>
        }
      </div>
    </article>
  `,
  styles: `
    :host { display: contents; }
    .cover-link { display: block; width: 100%; height: 100%; }
    .placeholder {
      display: grid;
      place-items: center;
      width: 100%;
      height: 100%;
      color: var(--kg-subtle);
      font-size: 2rem;
    }
    .fav-pos { position: absolute; top: 10px; right: 10px; }
    .title-link { color: inherit; }
    .title-link:hover { color: var(--kg-brand); }
    .desc {
      margin: 4px 0 0;
      font-size: .82rem;
      color: var(--kg-subtle);
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
  `,
})
export class BookCardComponent {
  readonly livro = input.required<Livro>();
  readonly cover = computed(() => coverUrl(this.livro()));
}
