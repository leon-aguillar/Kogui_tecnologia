import { Component, input } from '@angular/core';

@Component({
  selector: 'kg-book-grid-skeleton',
  template: `
    <div class="kg-book-grid" aria-busy="true" aria-label="Carregando livros">
      @for (n of items(); track n) {
        <div class="kg-book-card" aria-hidden="true">
          <div class="kg-book-cover-wrap kg-skeleton sk-cover"></div>
          <div class="kg-book-body">
            <div class="kg-skeleton sk-line"></div>
            <div class="kg-skeleton sk-line sk-short"></div>
          </div>
        </div>
      }
    </div>
  `,
  styles: `
    .sk-cover { border-radius: 0; }
    .sk-line { height: 14px; }
    .sk-short { width: 55%; }
  `,
})
export class BookGridSkeletonComponent {
  readonly count = input(8);
  protected items() {
    return Array.from({ length: this.count() }, (_, i) => i);
  }
}
