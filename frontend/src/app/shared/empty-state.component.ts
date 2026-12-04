import { Component, input } from '@angular/core';

@Component({
  selector: 'kg-empty-state',
  template: `
    <div class="kg-card empty">
      <i class="bi icon" [class]="icon()" aria-hidden="true"></i>
      <h2 class="title">{{ title() }}</h2>
      @if (text()) {
        <p class="text">{{ text() }}</p>
      }
      <div class="action"><ng-content /></div>
    </div>
  `,
  styles: `
    .empty {
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      gap: 6px;
      padding: 40px 20px;
    }
    .icon { font-size: 1.75rem; color: var(--kg-subtle); }
    .title { margin: 4px 0 0; font-size: 1rem; font-weight: 600; color: var(--kg-ink); }
    .text { margin: 0; font-size: .875rem; color: var(--kg-muted); max-width: 420px; }
    .action { margin-top: 12px; }
    .action:empty { display: none; }
  `,
})
export class EmptyStateComponent {
  readonly icon = input('bi-book');
  readonly title = input.required<string>();
  readonly text = input<string>('');
}
