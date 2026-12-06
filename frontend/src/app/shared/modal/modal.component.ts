import { AfterViewInit, Component, ElementRef, HostListener, input, output, viewChild } from '@angular/core';

@Component({
  selector: 'kg-modal',
  template: `
    <div class="scrim" (click)="closed.emit()"></div>
    <div class="dialog" role="dialog" aria-modal="true" aria-labelledby="kg-modal-title" tabindex="-1" #dialog>
      <div class="head">
        <h2 id="kg-modal-title" class="title">{{ title() }}</h2>
        <button type="button" class="kg-btn kg-btn-ghost kg-btn-sm" aria-label="Fechar" title="Fechar" (click)="closed.emit()">
          <i class="bi bi-x-lg" aria-hidden="true"></i>
        </button>
      </div>
      <ng-content />
    </div>
  `,
  styles: `
    :host { position: fixed; inset: 0; z-index: 300; display: grid; place-items: center; padding: 20px; }
    .scrim { position: absolute; inset: 0; background: var(--kg-ink); opacity: .45; }
    .dialog {
      position: relative;
      width: 100%;
      max-width: 480px;
      max-height: calc(100vh - 40px);
      overflow-y: auto;
      padding: 20px;
      background: var(--kg-surface);
      border: 1px solid var(--kg-border);
      border-radius: var(--kg-radius-card);
      box-shadow: var(--kg-shadow-hover);
    }
    .dialog:focus { outline: none; }
    .head { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 16px; }
    .title { margin: 0; font-size: 1rem; font-weight: 600; }
  `,
})
export class ModalComponent implements AfterViewInit {
  readonly title = input.required<string>();
  readonly closed = output<void>();
  private readonly dialog = viewChild.required<ElementRef<HTMLElement>>('dialog');

  ngAfterViewInit(): void {
    const el = this.dialog().nativeElement;
    const firstField = el.querySelector<HTMLElement>('input, textarea, select');
    (firstField ?? el).focus();
  }

  @HostListener('document:keydown.escape')
  onEscape(): void {
    this.closed.emit();
  }
}
