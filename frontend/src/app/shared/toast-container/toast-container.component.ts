import { Component, inject } from '@angular/core';
import { ToastService } from '../../core/feedback/toast.service';

@Component({
  selector: 'kg-toast-container',
  template: `
    <div class="toasts" aria-live="polite" role="status">
      @for (t of toast.toasts(); track t.id) {
        <div class="toast" [class.is-error]="t.kind === 'error'">
          <i class="bi" [class.bi-check-circle]="t.kind === 'success'" [class.bi-x-circle]="t.kind === 'error'" aria-hidden="true"></i>
          <span class="msg">{{ t.message }}</span>
          <button type="button" class="close" aria-label="Fechar aviso" title="Fechar aviso" (click)="toast.dismiss(t.id)">
            <i class="bi bi-x-lg" aria-hidden="true"></i>
          </button>
        </div>
      }
    </div>
  `,
  styles: `
    .toasts {
      position: fixed;
      right: 20px;
      bottom: 20px;
      z-index: 400;
      display: flex;
      flex-direction: column;
      gap: 8px;
      width: min(360px, calc(100vw - 40px));
    }
    .toast {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 12px 14px;
      background: var(--kg-surface);
      border: 1px solid var(--kg-border);
      border-left: 3px solid var(--kg-success);
      border-radius: var(--kg-radius);
      box-shadow: var(--kg-shadow-hover);
      font-size: .875rem;
      color: var(--kg-ink);
    }
    .toast > .bi { color: var(--kg-success); margin-top: 1px; }
    .toast.is-error { border-left-color: var(--kg-danger); }
    .toast.is-error > .bi { color: var(--kg-danger); }
    .msg { flex: 1; }
    .close {
      border: none;
      background: transparent;
      color: var(--kg-subtle);
      cursor: pointer;
      padding: 2px;
      line-height: 1;
    }
    .close:hover { color: var(--kg-ink); }
  `,
})
export class ToastContainerComponent {
  readonly toast = inject(ToastService);
}
