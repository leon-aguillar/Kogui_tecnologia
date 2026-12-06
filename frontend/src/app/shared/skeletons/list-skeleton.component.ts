import { Component, input } from '@angular/core';

@Component({
  selector: 'kg-list-skeleton',
  template: `
    <div class="kg-table-wrap rows" aria-busy="true" aria-label="Carregando">
      @for (n of items(); track n) {
        <div class="kg-skeleton row" aria-hidden="true"></div>
      }
    </div>
  `,
  styles: `
    .rows { display: flex; flex-direction: column; gap: 10px; padding: 16px; }
    .row { height: 54px; }
  `,
})
export class ListSkeletonComponent {
  readonly count = input(5);
  protected items() {
    return Array.from({ length: this.count() }, (_, i) => i);
  }
}
