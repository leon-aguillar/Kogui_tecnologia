import { Component, computed, input, output } from '@angular/core';

@Component({
  selector: 'kg-pagination',
  template: `
    @if (total() > 0) {
      <nav class="pg" aria-label="Paginação">
        <span class="info kg-mono">Mostrando {{ from() }}–{{ to() }} de {{ total() }}</span>
        @if (totalPages() > 1) {
          <div class="ctrl">
            <button type="button" class="kg-btn kg-btn-secondary kg-btn-sm" [disabled]="page() <= 1"
                    aria-label="Página anterior" title="Página anterior" (click)="go(page() - 1)">
              <i class="bi bi-chevron-left" aria-hidden="true"></i>
            </button>
            @for (p of pages(); track $index) {
              @if (p === null) {
                <span class="gap" aria-hidden="true">…</span>
              } @else {
                <button type="button" class="kg-btn kg-btn-secondary kg-btn-sm num kg-mono"
                        [class.is-current]="p === page()" [attr.aria-current]="p === page() ? 'page' : null"
                        [attr.aria-label]="'Página ' + p" (click)="go(p)">{{ p }}</button>
              }
            }
            <button type="button" class="kg-btn kg-btn-secondary kg-btn-sm" [disabled]="page() >= totalPages()"
                    aria-label="Próxima página" title="Próxima página" (click)="go(page() + 1)">
              <i class="bi bi-chevron-right" aria-hidden="true"></i>
            </button>
          </div>
        }
      </nav>
    }
  `,
  styles: `
    .pg {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
      margin-top: 18px;
    }
    .info { font-size: .8rem; color: var(--kg-muted); }
    .ctrl { display: flex; align-items: center; gap: 6px; }
    .num { min-width: 34px; padding: 0 8px; }
    .num.is-current {
      border-color: var(--kg-brand);
      background: var(--kg-brand-tint);
      color: var(--kg-brand);
    }
    .gap { padding: 0 4px; color: var(--kg-subtle); }
  `,
})
export class PaginationComponent {
  readonly page = input.required<number>();
  readonly pageSize = input.required<number>();
  readonly total = input.required<number>();
  readonly pageChange = output<number>();

  readonly totalPages = computed(() => Math.max(1, Math.ceil(this.total() / this.pageSize())));
  readonly from = computed(() => (this.page() - 1) * this.pageSize() + 1);
  readonly to = computed(() => Math.min(this.page() * this.pageSize(), this.total()));

  readonly pages = computed<(number | null)[]>(() => {
    const last = this.totalPages();
    const current = this.page();
    const wanted = new Set<number>([1, last, current - 1, current, current + 1]);
    const sorted = [...wanted].filter((n) => n >= 1 && n <= last).sort((a, b) => a - b);
    const out: (number | null)[] = [];
    sorted.forEach((n, i) => {
      if (i > 0 && n - sorted[i - 1] > 1) {
        out.push(null);
      }
      out.push(n);
    });
    return out;
  });

  go(p: number): void {
    if (p >= 1 && p <= this.totalPages() && p !== this.page()) {
      this.pageChange.emit(p);
    }
  }
}
