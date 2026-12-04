import { Component, input } from '@angular/core';

@Component({
  selector: 'kg-page-header',
  template: `
    <header class="ph">
      <div class="ph-text">
        @if (editorial()) {
          <h1 class="kg-title-editorial ph-editorial">{{ title() }}</h1>
        } @else {
          <h1 class="kg-title-page">{{ title() }}</h1>
        }
        @if (subtitle()) {
          <p class="kg-subtitle">{{ subtitle() }}</p>
        }
      </div>
      <div class="ph-actions"><ng-content /></div>
    </header>
  `,
  styles: `
    .ph {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 22px;
    }
    .ph-editorial { font-size: 2rem; }
    .ph-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    @media (max-width: 639px) { .ph-editorial { font-size: 1.75rem; } }
  `,
})
export class PageHeaderComponent {
  readonly title = input.required<string>();
  readonly subtitle = input<string>('');
  readonly editorial = input(false);
}
